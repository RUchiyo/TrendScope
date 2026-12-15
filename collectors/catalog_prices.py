"""Импорт ручного каталога цен из CSV или XLSX в SQLite.

Один строка файла — одно наблюдение цены одного предложения. Строки без
цены используются только для добавления или обновления сведений о модели.
Импорт не выдумывает данные: продавец, вариант, валюта, дата, площадка и
ссылка берутся из файла.
"""

import argparse
import csv
import sqlite3
from math import isfinite
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

from database.db import get_connection, initialize_database


REQUIRED_COLUMNS = ("item", "name")

PRICE_COLUMNS = (
    "seller",
    "variant",
    "price",
    "currency",
    "observed_at",
    "source_name",
    "source_url",
)

METADATA_COLUMNS = ("series", "description", "brand", "official_url")

DEFAULT_CATEGORY = "Небольшие игрушки и коллекционные товары"
VALID_CATEGORIES = {
    DEFAULT_CATEGORY,
    "Компактная электроника",
}


def _cell_text(value):
    """Приводит значение ячейки к строке без лишних пробелов."""
    if value is None:
        return ""

    if isinstance(value, datetime):
        return value.date().isoformat()

    if isinstance(value, date):
        return value.isoformat()

    return str(value).strip()


def read_table(path):
    """Читает CSV или XLSX и возвращает строки вместе с номерами строк."""
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix == ".xlsx":
        return _read_xlsx(path)
    if suffix in (".csv", ".txt"):
        return _read_csv(path)

    raise ValueError("Поддерживаются файлы CSV и XLSX.")


def _read_csv(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError("В CSV нет строки заголовков.")

        headers = [header.strip() for header in reader.fieldnames]
        rows = []

        for line_number, row in enumerate(reader, start=2):
            normalized = {
                header: _cell_text(row.get(original))
                for header, original in zip(headers, reader.fieldnames)
            }
            if any(normalized.values()):
                rows.append((line_number, normalized))

    return headers, rows


def _read_xlsx(path):
    try:
        from openpyxl import load_workbook
    except ImportError as error:  # pragma: no cover - зависит от окружения
        raise ValueError(
            "Для чтения XLSX установите openpyxl: pip install -r requirements.txt"
        ) from error

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = (
            workbook["Каталог"]
            if "Каталог" in workbook.sheetnames
            else workbook.active
        )

        rows_iterator = sheet.iter_rows(values_only=True)
        header_row = next(rows_iterator, None)
        if header_row is None:
            raise ValueError("Лист каталога пуст.")

        headers = [_cell_text(value) for value in header_row]
        rows = []

        for line_number, row in enumerate(rows_iterator, start=2):
            normalized = {
                header: _cell_text(value)
                for header, value in zip(headers, row)
                if header
            }
            if any(normalized.values()):
                rows.append((line_number, normalized))

        return headers, rows
    finally:
        workbook.close()


def _validate_headers(headers):
    missing = [column for column in REQUIRED_COLUMNS if column not in headers]
    if missing:
        raise ValueError(
            "В файле нет обязательных колонок: " + ", ".join(missing)
        )


def _validate_http_url(line_number, value, column):
    """Проверяет URL из файла импорта до вывода его в интерфейсе."""
    try:
        parsed_url = urlsplit(value)
    except ValueError as error:
        raise ValueError(
            f"Строка {line_number}: некорректный URL в колонке {column}."
        ) from error

    if (
        parsed_url.scheme not in ("https", "http")
        or not parsed_url.netloc
        or not parsed_url.hostname
    ):
        raise ValueError(
            f"Строка {line_number}: {column} должна содержать полный "
            "HTTP(S)-адрес с доменным именем."
        )

    if parsed_url.hostname.lower() in ("example.com", "www.example.com"):
        raise ValueError(
            f"Строка {line_number}: example.com — пример адреса из шаблона, "
            f"замените его реальной страницей в колонке {column}."
        )


def _parse_price_row(line_number, row):
    values = {key: _cell_text(row.get(key)) for key in PRICE_COLUMNS}

    for column in PRICE_COLUMNS:
        if not values[column]:
            raise ValueError(
                f"Строка {line_number}: для цены заполните колонку {column}."
            )

    try:
        price = float(values["price"].replace(",", "."))
    except ValueError as error:
        raise ValueError(
            f"Строка {line_number}: цена должна быть числом, "
            f"получено «{values['price']}»."
        ) from error

    if not isfinite(price) or price < 0:
        raise ValueError(
            f"Строка {line_number}: цена должна быть конечным "
            "неотрицательным числом."
        )

    currency = values["currency"].upper()
    if len(currency) != 3 or not currency.isalpha():
        raise ValueError(
            f"Строка {line_number}: валюта должна быть кодом из трёх букв, "
            f"например RUB, USD или EUR."
        )

    try:
        observed_at = date.fromisoformat(values["observed_at"])
    except ValueError as error:
        raise ValueError(
            f"Строка {line_number}: дата должна быть в формате ГГГГ-ММ-ДД, "
            f"получено «{values['observed_at']}»."
        ) from error

    _validate_http_url(line_number, values["source_url"], "source_url")

    return {
        "seller": values["seller"],
        "variant": values["variant"],
        "price": round(price, 2),
        "currency": currency,
        "observed_at": observed_at.isoformat(),
        "source_name": values["source_name"],
        "source_url": values["source_url"],
    }


def _ensure_item(connection, item_name, category=None):
    selected_category = _cell_text(category) or DEFAULT_CATEGORY
    if selected_category not in VALID_CATEGORIES:
        raise ValueError(
            "Категория должна быть одной из: "
            + ", ".join(sorted(VALID_CATEGORIES))
            + "."
        )

    connection.execute(
        """
        INSERT OR IGNORE INTO tracked_items
            (name, description, category, is_user_added)
        VALUES (?, ?, ?, 1)
        """,
        (
            item_name,
            f"Товарная тема каталога: {item_name}",
            selected_category,
        ),
    )

    # Любая тема, пришедшая через ручной импорт, должна отображаться
    # в каталоге. У уже существующих основных тем этот флаг не мешает
    # отображению, а старые несвязанные записи остаются скрытыми.
    connection.execute(
        "UPDATE tracked_items SET is_user_added = 1 WHERE name = ?",
        (item_name,),
    )

    # При явном указании категории обновляем тему; без неё сохраняем
    # существующее значение или используем категорию по умолчанию.
    if _cell_text(category):
        connection.execute(
            "UPDATE tracked_items SET category = ? WHERE name = ?",
            (selected_category, item_name),
        )

    return connection.execute(
        "SELECT id FROM tracked_items WHERE name = ?",
        (item_name,),
    ).fetchone()["id"]


def _ensure_product(connection, item_name, row):
    item_id = _ensure_item(connection, item_name, row.get("category"))
    name = _cell_text(row.get("name"))

    connection.execute(
        """
        INSERT OR IGNORE INTO products
            (tracked_item_id, name, brand, series, description, official_url)
        VALUES (?, ?, NULL, NULL, NULL, NULL)
        """,
        (item_id, name),
    )
    product = connection.execute(
        """
        SELECT id, brand, series, description, official_url
        FROM products
        WHERE tracked_item_id = ? AND name = ?
        """,
        (item_id, name),
    ).fetchone()

    updates = {
        column: _cell_text(row.get(column))
        for column in METADATA_COLUMNS
        if _cell_text(row.get(column))
    }

    if updates:
        assignments = ", ".join(f"{column} = ?" for column in updates)
        connection.execute(
            f"UPDATE products SET {assignments} WHERE id = ?",
            (*updates.values(), product["id"]),
        )

    return product["id"], bool(updates)


def _ensure_source(connection, source_name, source_url):
    connection.execute(
        """
        INSERT OR IGNORE INTO sources (name, url, description)
        VALUES (?, ?, ?)
        """,
        (
            source_name,
            source_url,
            "Площадка из ручного импорта цен TrendScope.",
        ),
    )
    source = connection.execute(
        "SELECT id, url FROM sources WHERE name = ?",
        (source_name,),
    ).fetchone()

    if not source["url"]:
        connection.execute(
            "UPDATE sources SET url = ? WHERE id = ?",
            (source_url, source["id"]),
        )

    return source["id"]


def _ensure_offer(connection, product_id, source_id, price_row):
    external_id = "manual:{product}:{seller}:{variant}".format(
        product=product_id,
        seller=price_row["seller"],
        variant=price_row["variant"],
    )

    offer = connection.execute(
        """
        SELECT id
        FROM offers
        WHERE source_id = ? AND external_id = ?
        """,
        (source_id, external_id),
    ).fetchone()

    if offer is not None:
        connection.execute(
            "UPDATE offers SET url = ?, is_active = 1 WHERE id = ?",
            (price_row["source_url"], offer["id"]),
        )
        return offer["id"], False

    cursor = connection.execute(
        """
        INSERT INTO offers
            (product_id, source_id, external_id, seller, variant, url, is_active)
        VALUES (?, ?, ?, ?, ?, ?, 1)
        """,
        (
            product_id,
            source_id,
            external_id,
            price_row["seller"],
            price_row["variant"],
            price_row["source_url"],
        ),
    )
    return cursor.lastrowid, True


def import_catalog(path):
    """Импортирует файл и возвращает счётчики изменений."""
    headers, rows = read_table(path)
    _validate_headers(headers)

    stats = {
        "rows": len(rows),
        "metadata_rows": 0,
        "offers_created": 0,
        "prices_inserted": 0,
        "prices_skipped": 0,
    }

    # Категория относится к товарной теме, а не к отдельному предложению.
    # Не допускаем противоречивые значения для одной темы в одном файле.
    categories_by_item = {}
    for line_number, row in rows:
        item_name = _cell_text(row.get("item"))
        category = _cell_text(row.get("category"))
        if category:
            if category not in VALID_CATEGORIES:
                raise ValueError(
                    f"Строка {line_number}: неизвестная категория {category!r}. "
                    "Используйте одну из категорий, указанных в шаблоне."
                )
            previous_category = categories_by_item.get(item_name)
            if previous_category and previous_category != category:
                raise ValueError(
                    f"Строка {line_number}: у товарной темы {item_name!r} "
                    f"уже указана категория {previous_category!r}; "
                    "одна тема не может одновременно относиться к двум категориям."
                )
            categories_by_item[item_name] = category

    initialize_database()
    connection = get_connection()

    try:
        with connection:
            for line_number, row in rows:
                item_name = _cell_text(row.get("item"))
                if not item_name:
                    raise ValueError(
                        f"Строка {line_number}: заполните товарную тему (item)."
                    )

                product_name = _cell_text(row.get("name"))
                if not product_name:
                    raise ValueError(
                        f"Строка {line_number}: заполните название модели (name)."
                    )

                for column in ("official_url", "source_url"):
                    url_value = _cell_text(row.get(column))
                    if url_value:
                        _validate_http_url(line_number, url_value, column)

                product_id, updated = _ensure_product(connection, item_name, row)
                if updated:
                    stats["metadata_rows"] += 1

                if not _cell_text(row.get("price")):
                    # Строка только со справочными сведениями о модели.
                    continue

                price_row = _parse_price_row(line_number, row)
                source_id = _ensure_source(
                    connection,
                    price_row["source_name"],
                    price_row["source_url"],
                )
                offer_id, created = _ensure_offer(
                    connection,
                    product_id,
                    source_id,
                    price_row,
                )
                if created:
                    stats["offers_created"] += 1

                existing = connection.execute(
                    """
                    SELECT price, currency
                    FROM price_observations
                    WHERE offer_id = ? AND observed_at = ?
                    """,
                    (offer_id, price_row["observed_at"]),
                ).fetchone()

                if existing is not None:
                    if (
                        abs(existing["price"] - price_row["price"]) > 0.005
                        or existing["currency"] != price_row["currency"]
                    ):
                        raise ValueError(
                            f"Строка {line_number}: для этого предложения "
                            f"уже есть другая цена или валюта "
                            f"на {price_row['observed_at']}."
                        )
                    stats["prices_skipped"] += 1
                    continue

                connection.execute(
                    """
                    INSERT INTO price_observations
                        (offer_id, price, currency, observed_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        offer_id,
                        price_row["price"],
                        price_row["currency"],
                        price_row["observed_at"],
                    ),
                )
                stats["prices_inserted"] += 1
    finally:
        connection.close()

    return stats


def main():
    parser = argparse.ArgumentParser(
        description="Импорт ручного каталога цен CSV/XLSX в базу TrendScope."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default="data/imports/catalog_template.xlsx",
        help="Путь к CSV или XLSX (по умолчанию data/imports/catalog_template.xlsx).",
    )
    args = parser.parse_args()

    try:
        stats = import_catalog(Path(args.path))
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"Ошибка импорта: {error}\n")

    print("Импорт каталога завершён.")
    print(f"Строк в файле: {stats['rows']}")
    print(f"Строк со сведениями о модели: {stats['metadata_rows']}")
    print(f"Добавлено предложений: {stats['offers_created']}")
    print(f"Добавлено наблюдений цен: {stats['prices_inserted']}")
    print(f"Пропущено повторных цен: {stats['prices_skipped']}")


if __name__ == "__main__":
    main()

"""Импорт ручной CSV-выгрузки Google Trends в SQLite."""

import argparse
import csv
import sqlite3

from datetime import date
from pathlib import Path

from database.db import get_connection
from database.bootstrap import ensure_database_ready


METRIC = "interest_index"
UNIT = "relative_index_0_100"
SOURCE_URL = "https://trends.google.com/trends/"
DATE_HEADERS = {"неделя", "week", "дата", "date"}


def read_csv_file(csv_path):
    """Читает и проверяет CSV-выгрузку Google Trends."""
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.reader(file))

    header_index = next(
        (
            index
            for index, row in enumerate(rows)
            if row and row[0].strip().lower() in DATE_HEADERS
        ),
        None,
    )

    if header_index is None:
        raise ValueError(
            "Не найдена строка заголовков с датой "
            "(ожидается «Неделя» или «Week»)."
        )

    headers = [value.strip() for value in rows[header_index]]
    if len(headers) < 2:
        raise ValueError("В CSV нет столбцов с поисковыми запросами.")

    category_row = next(
        (
            row for row in rows[:header_index]
            if row
            and row[0].strip().lower().startswith(("категория:", "category:"))
        ),
        None,
    )
    if category_row is None:
        raise ValueError(
            "Не найдены метаданные категории Google Trends. "
            "Экспортируйте файл с категорией «Все категории»."
        )

    category_value = category_row[0].split(":", 1)[1].strip().casefold()
    if category_value not in {"все категории", "all categories"}:
        raise ValueError(
            "Поддерживается только выгрузка Google Trends с категорией "
            "«Все категории»."
        )

    regions = set()
    for header in headers[1:]:
        if ":" not in header:
            raise ValueError(
                f"В заголовке {header!r} не указан регион. "
                "Ожидается формат «Название: (Россия)»."
            )
        region = header.split(":", 1)[1].strip().strip("()").strip().casefold()
        regions.add(region)

    if not regions or not regions.issubset({"россия", "russia"}):
        raise ValueError(
            "Поддерживается только регион Россия. Проверьте регион "
            "в заголовках столбцов Google Trends."
        )

    item_names = [
        header.split(":", 1)[0].strip()
        for header in headers[1:]
    ]

    if any(not name for name in item_names):
        raise ValueError("Обнаружен пустой заголовок поискового запроса.")
    if len(item_names) != len(set(item_names)):
        raise ValueError("В CSV обнаружены повторяющиеся товарные темы.")

    observations = []
    seen_points = set()

    for line_number, row in enumerate(
        rows[header_index + 1:],
        start=header_index + 2,
    ):
        if not row or all(not cell.strip() for cell in row):
            continue
        if len(row) != len(headers):
            raise ValueError(
                f"Неверное количество столбцов в строке {line_number}."
            )

        try:
            observed_at = date.fromisoformat(row[0].strip()).isoformat()
        except ValueError as error:
            raise ValueError(
                f"Некорректная дата в строке {line_number}."
            ) from error

        for item_name, raw_value in zip(item_names, row[1:]):
            try:
                value = float(raw_value.strip().replace(",", "."))
            except ValueError as error:
                raise ValueError(
                    f"Некорректное значение в строке {line_number}."
                ) from error

            if not 0 <= value <= 100:
                raise ValueError(
                    f"Значение вне диапазона 0–100 в строке {line_number}."
                )

            point_key = (item_name, observed_at)
            if point_key in seen_points:
                raise ValueError(
                    f"Повторная дата для товара {item_name}: {observed_at}."
                )
            seen_points.add(point_key)

            observations.append({
                "item_name": item_name,
                "value": value,
                "observed_at": observed_at,
            })

    if not observations:
        raise ValueError("В CSV нет наблюдений.")

    return item_names, observations


def import_google_trends(csv_path, prepare_database=True):
    """Импортирует CSV в базу, пропуская уже существующие точки."""
    item_names, observations = read_csv_file(csv_path)
    if prepare_database:
        ensure_database_ready()
    dates = sorted({row["observed_at"] for row in observations})

    source_name = (
        f"Google Trends — Россия — {dates[0]} — {dates[-1]} — "
        f"{', '.join(item_names)}"
    )
    source_description = (
        "Ручная недельная выгрузка Google Trends. Регион: Россия. "
        "Категория: все категории. "
        f"Поисковые запросы: {', '.join(item_names)}. "
        "Значения — относительный индекс 0–100 в рамках этой выгрузки, "
        "не количество запросов, продаж или покупок."
    )

    connection = get_connection()
    inserted = 0
    skipped = 0

    try:
        with connection:
            item_ids = {}
            for item_name in item_names:
                row = connection.execute(
                    "SELECT id FROM tracked_items WHERE name = ?",
                    (item_name,),
                ).fetchone()
                if row is None:
                    raise ValueError(
                        f"Товарная тема отсутствует в базе: {item_name}. "
                        "Сначала добавьте её в каталог."
                    )
                item_ids[item_name] = row["id"]

            connection.execute(
                """
                INSERT OR IGNORE INTO sources (name, url, description)
                VALUES (?, ?, ?)
                """,
                (source_name, SOURCE_URL, source_description),
            )
            source_id = connection.execute(
                "SELECT id FROM sources WHERE name = ?",
                (source_name,),
            ).fetchone()["id"]

            for observation in observations:
                item_id = item_ids[observation["item_name"]]
                exists = connection.execute(
                    """
                    SELECT value
                    FROM popularity_observations
                    WHERE tracked_item_id = ?
                        AND product_id IS NULL
                        AND source_id = ?
                        AND metric = ?
                        AND observed_at = ?
                    """,
                    (
                        item_id,
                        source_id,
                        METRIC,
                        observation["observed_at"],
                    ),
                ).fetchone()

                if exists:
                    if abs(float(exists["value"]) - observation["value"]) > 1e-9:
                        raise ValueError(
                            f"Для товара {observation['item_name']} уже есть "
                            f"другое значение индекса на дату "
                            f"{observation['observed_at']} в этом наборе Google Trends."
                        )
                    skipped += 1
                    continue

                connection.execute(
                    """
                    INSERT INTO popularity_observations (
                        tracked_item_id, product_id, source_id,
                        metric, value, unit, observed_at
                    )
                    VALUES (?, NULL, ?, ?, ?, ?, ?)
                    """,
                    (
                        item_id,
                        source_id,
                        METRIC,
                        observation["value"],
                        UNIT,
                        observation["observed_at"],
                    ),
                )
                inserted += 1
    finally:
        connection.close()

    return inserted, skipped, len(observations)


def main():
    parser = argparse.ArgumentParser(
        description="Импорт Google Trends CSV в базу TrendScope."
    )
    parser.add_argument(
        "csv_path",
        nargs="?",
        default="data/imports/google_trends.csv",
        help="Путь к CSV-файлу (по умолчанию data/imports/google_trends.csv).",
    )
    args = parser.parse_args()

    try:
        inserted, skipped, total = import_google_trends(Path(args.csv_path))
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"Ошибка импорта: {error}\n")

    print("Импорт Google Trends завершён.")
    print(f"Всего записей в файле: {total}")
    print(f"Добавлено: {inserted}")
    print(f"Пропущено повторных записей: {skipped}")


if __name__ == "__main__":
    main()

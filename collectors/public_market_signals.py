"""Импорт публичных рыночных индикаторов из проверенного CSV-снимка.

Эти ряды не смешиваются с Google Trends: для каждой метрики и единицы
измерения сохраняется отдельное наблюдение с источником и периодом.
"""

import csv
import sqlite3
from datetime import date
from math import isfinite
from pathlib import Path
from urllib.parse import urlsplit

from database.db import get_connection, initialize_database


REQUIRED_COLUMNS = (
    "item", "metric", "value", "unit", "observed_at",
    "source_name", "source_url", "description",
)


def read_signals(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError("В CSV нет заголовков.")
        missing = [name for name in REQUIRED_COLUMNS if name not in reader.fieldnames]
        if missing:
            raise ValueError("Не хватает колонок: " + ", ".join(missing))
        rows = []
        for line_number, row in enumerate(reader, start=2):
            item = (row.get("item") or "").strip()
            metric = (row.get("metric") or "").strip()
            unit = (row.get("unit") or "").strip()
            source_name = (row.get("source_name") or "").strip()
            source_url = (row.get("source_url") or "").strip()
            description = (row.get("description") or "").strip()
            try:
                value = float((row.get("value") or "").strip().replace(",", "."))
                observed_at = date.fromisoformat((row.get("observed_at") or "").strip()).isoformat()
                parsed = urlsplit(source_url)
            except (ValueError, TypeError) as error:
                raise ValueError(f"Строка {line_number}: неверное число, дата или URL.") from error
            if not item or not metric or not unit or not source_name or not description:
                raise ValueError(f"Строка {line_number}: пустое обязательное поле.")
            if not isfinite(value) or value < 0:
                raise ValueError(f"Строка {line_number}: показатель должен быть конечным и неотрицательным.")
            if parsed.scheme not in ("https", "http") or not parsed.netloc:
                raise ValueError(f"Строка {line_number}: нужен полный HTTP(S)-URL.")
            rows.append({
                "item": item, "metric": metric, "value": value, "unit": unit,
                "observed_at": observed_at, "source_name": source_name,
                "source_url": source_url, "description": description,
            })
    if not rows:
        raise ValueError("В CSV нет строк с наблюдениями.")
    return rows


def import_public_market_signals(path):
    rows = read_signals(path)
    initialize_database()
    connection = get_connection()
    inserted = skipped = 0
    try:
        with connection:
            for row in rows:
                connection.execute(
                    """
                    INSERT OR IGNORE INTO tracked_items
                        (name, description, category, is_user_added)
                    VALUES (?, ?, ?, 1)
                    """,
                    (row["item"], "Товарная тема из публичного рыночного обзора.",
                     "Небольшие игрушки и коллекционные товары"),
                )
                item_id = connection.execute(
                    "SELECT id FROM tracked_items WHERE name = ?",
                    (row["item"],),
                ).fetchone()["id"]

                connection.execute(
                    """
                    INSERT OR IGNORE INTO sources (name, url, description)
                    VALUES (?, ?, ?)
                    """,
                    (row["source_name"], row["source_url"], row["description"]),
                )
                source = connection.execute(
                    "SELECT id FROM sources WHERE name = ?",
                    (row["source_name"],),
                ).fetchone()
                source_id = source["id"]
                existing = connection.execute(
                    """
                    SELECT value FROM popularity_observations
                    WHERE tracked_item_id = ? AND product_id IS NULL
                      AND source_id = ? AND metric = ? AND unit = ?
                      AND observed_at = ?
                    """,
                    (item_id, source_id, row["metric"], row["unit"], row["observed_at"]),
                ).fetchone()
                if existing is not None:
                    if abs(float(existing["value"]) - row["value"]) > 1e-9:
                        raise ValueError(
                            f"Конфликт показателя {row['metric']} для "
                            f"{row['item']} на дату {row['observed_at']}."
                        )
                    skipped += 1
                    continue
                connection.execute(
                    """
                    INSERT INTO popularity_observations
                        (tracked_item_id, product_id, source_id, metric, value, unit, observed_at)
                    VALUES (?, NULL, ?, ?, ?, ?, ?)
                    """,
                    (item_id, source_id, row["metric"], row["value"],
                     row["unit"], row["observed_at"]),
                )
                inserted += 1
    finally:
        connection.close()
    return {"rows": len(rows), "inserted": inserted, "skipped": skipped}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Импорт публичных рыночных индикаторов.")
    parser.add_argument("csv_path", nargs="?", default="data/imports/public_market_signals_2026-12-19.csv")
    args = parser.parse_args()
    stats = import_public_market_signals(Path(args.csv_path))
    print(f"Всего строк: {stats['rows']}; добавлено: {stats['inserted']}; пропущено повторов: {stats['skipped']}")

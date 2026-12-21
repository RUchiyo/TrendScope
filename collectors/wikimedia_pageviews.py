"""Еженедельная выгрузка открытой статистики просмотров страниц Wikimedia.

Это разрешённый публичный сигнал внимания к энциклопедическим статьям,
а не оценка продаж или спроса на товар. Источники и ограничения хранятся
отдельно от Google Trends и ценовых наблюдений.
"""
import argparse
import csv
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote

import requests

from database.db import get_connection, initialize_database


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WEEKLY_DIR = PROJECT_ROOT / "data" / "imports" / "weekly"
METRIC = "wikimedia_pageviews_weekly"
UNIT = "pageviews_per_week"
SOURCE_NAME = "Wikimedia Pageviews — English Wikipedia — weekly"
SOURCE_URL = "https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/"
SOURCE_DESCRIPTION = (
    "Публичная статистика просмотров отдельных страниц английской Wikipedia "
    "(Wikimedia Analytics API), недельная периодичность. Метрика описывает "
    "просмотры статьи, а не продажи, покупки или точный спрос на товар."
)
USER_AGENT = (
    "TrendScope/1.0 (https://github.com/RUchiyo/TrendScope; educational project)"
)
PAGE_TITLES = {
    "Labubu": "Labubu",
    "Hot Wheels": "Hot_Wheels",
    "Tamagotchi": "Tamagotchi",
}
CSV_FIELDS = ("item", "page_title", "value", "unit", "observed_at")


def _parse_api_timestamp(value):
    """Преобразует метку Wikimedia YYYYMMDD00 в ISO-дату."""
    try:
        return datetime.strptime(value[:8], "%Y%m%d").date().isoformat()
    except (TypeError, ValueError, IndexError) as error:
        raise ValueError(f"Некорректная дата Wikimedia: {value!r}") from error


def _existing_latest_dates(directory):
    latest = {}
    if not directory.exists():
        return latest
    for csv_path in sorted(directory.glob("wikimedia_pageviews_*.csv")):
        with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                item = (row.get("item") or "").strip()
                observed_at = (row.get("observed_at") or "").strip()
                if not item or not observed_at:
                    continue
                try:
                    parsed = date.fromisoformat(observed_at)
                except ValueError:
                    continue
                if item not in latest or parsed > latest[item]:
                    latest[item] = parsed
    return latest


def _request_pageviews(item, page_title, start_date, end_date, session):
    encoded_title = quote(page_title.replace(" ", "_"), safe="_()")
    url = (
        "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
        f"en.wikipedia.org/all-access/user/{encoded_title}/weekly/"
        f"{start_date:%Y%m%d}00/{end_date:%Y%m%d}00"
    )
    for attempt in range(4):
        response = session.get(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            timeout=(8, 25),
        )
        if response.status_code == 404:
            print(f"Нет данных Wikimedia для {item} ({page_title!r}); возможно, нулевые или ещё не загруженные просмотры.")
            return []
        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After", "5")
            try:
                delay = max(5, min(120, int(float(retry_after))))
            except ValueError:
                delay = 5
            if attempt == 3:
                response.raise_for_status()
            print(f"Wikimedia ограничила частоту запросов; пауза {delay} сек.")
            time.sleep(delay)
            continue
        response.raise_for_status()
        payload = response.json()
        observations = []
        for record in payload.get("items", []):
            value = record.get("views")
            observed_at = _parse_api_timestamp(record.get("timestamp", ""))
            if not isinstance(value, int) or value < 0:
                continue
            observations.append({
                "item": item,
                "page_title": page_title,
                "value": value,
                "unit": UNIT,
                "observed_at": observed_at,
            })
        return observations
    return []


def collect_weekly_pageviews(output_dir=WEEKLY_DIR, today=None):
    """Скачивает новые завершённые недельные точки и сохраняет их в CSV."""
    today = today or date.today()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    latest = _existing_latest_dates(output_dir)
    end_date = today - timedelta(days=1)
    session = requests.Session()
    collected = []

    try:
        for index, (item, page_title) in enumerate(PAGE_TITLES.items()):
            if item in latest:
                start_date = latest[item] + timedelta(days=1)
            else:
                start_date = end_date - timedelta(days=365)
            if start_date > end_date:
                continue

            try:
                rows = _request_pageviews(
                    item, page_title, start_date, end_date, session
                )
            except requests.RequestException as error:
                print(f"Ошибка Wikimedia для {item}: {error}")
                rows = []
            collected.extend(rows)
            # Один последовательный запрос в секунду: без параллельной нагрузки.
            if index < len(PAGE_TITLES) - 1:
                time.sleep(1)
    finally:
        session.close()

    if not collected:
        print("Новых недельных точек Wikimedia нет; файлы не изменены.")
        return {"inserted": 0, "path": None}

    output_path = output_dir / f"wikimedia_pageviews_{today.isoformat()}.csv"
    existing_keys = set()
    if output_path.exists():
        with output_path.open("r", encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                existing_keys.add((row.get("item"), row.get("observed_at")))

    new_rows = [
        row for row in collected
        if (row["item"], row["observed_at"]) not in existing_keys
    ]
    if new_rows:
        write_header = not output_path.exists()
        with output_path.open("a", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
            if write_header:
                writer.writeheader()
            writer.writerows(new_rows)

    print(
        f"Wikimedia: получено {len(collected)} точек, "
        f"добавлено в {output_path.name}: {len(new_rows)}."
    )
    return {"inserted": len(new_rows), "path": str(output_path)}


def import_wikimedia_pageviews(csv_path):
    """Идемпотентно импортирует CSV в таблицу наблюдений поисковых сигналов."""
    csv_path = Path(csv_path)
    required = set(CSV_FIELDS)
    rows = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError(
                f"{csv_path}: ожидаются колонки " + ", ".join(CSV_FIELDS)
            )
        for line_number, row in enumerate(reader, start=2):
            item = (row.get("item") or "").strip()
            page_title = (row.get("page_title") or "").strip()
            unit = (row.get("unit") or "").strip()
            try:
                observed_at = date.fromisoformat(
                    (row.get("observed_at") or "").strip()
                ).isoformat()
                value = int((row.get("value") or "").strip())
            except (TypeError, ValueError) as error:
                raise ValueError(
                    f"{csv_path}, строка {line_number}: неверная дата или число."
                ) from error
            if not item or not page_title or unit != UNIT or value < 0:
                raise ValueError(
                    f"{csv_path}, строка {line_number}: неверные значения."
                )
            rows.append((item, page_title, value, observed_at))

    if not rows:
        return {"rows": 0, "inserted": 0, "skipped": 0}

    initialize_database()
    connection = get_connection()
    inserted = skipped = 0
    try:
        with connection:
            connection.execute(
                """
                INSERT OR IGNORE INTO sources (name, url, description)
                VALUES (?, ?, ?)
                """,
                (SOURCE_NAME, SOURCE_URL, SOURCE_DESCRIPTION),
            )
            source_id = connection.execute(
                "SELECT id FROM sources WHERE name = ?",
                (SOURCE_NAME,),
            ).fetchone()["id"]

            for item, page_title, value, observed_at in rows:
                tracked = connection.execute(
                    "SELECT id FROM tracked_items WHERE name = ?",
                    (item,),
                ).fetchone()
                if tracked is None:
                    raise ValueError(
                        f"Товарная тема отсутствует в базе: {item!r}."
                    )
                existing = connection.execute(
                    """
                    SELECT value
                    FROM popularity_observations
                    WHERE tracked_item_id = ? AND product_id IS NULL
                      AND source_id = ? AND metric = ? AND observed_at = ?
                    """,
                    (tracked["id"], source_id, METRIC, observed_at),
                ).fetchone()
                if existing is not None:
                    if int(existing["value"]) != value:
                        raise ValueError(
                            f"Конфликт Wikimedia для {item} на {observed_at}."
                        )
                    skipped += 1
                    continue
                connection.execute(
                    """
                    INSERT INTO popularity_observations
                        (tracked_item_id, product_id, source_id, metric,
                         value, unit, observed_at)
                    VALUES (?, NULL, ?, ?, ?, ?, ?)
                    """,
                    (tracked["id"], source_id, METRIC, value, UNIT, observed_at),
                )
                inserted += 1
    finally:
        connection.close()

    return {"rows": len(rows), "inserted": inserted, "skipped": skipped}


def main():
    parser = argparse.ArgumentParser(
        description="Сбор открытой недельной статистики Wikimedia."
    )
    parser.add_argument(
        "--output-dir",
        default=str(WEEKLY_DIR),
        help="Папка для CSV (по умолчанию data/imports/weekly).",
    )
    args = parser.parse_args()
    collect_weekly_pageviews(Path(args.output_dir))


if __name__ == "__main__":
    main()

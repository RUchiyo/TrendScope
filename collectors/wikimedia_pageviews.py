"""Weekly collection of public Wikimedia page-view metrics.

These observations measure views of selected English-Wikipedia articles.
They are contextual attention signals, not search queries, purchases, or sales.
"""

from __future__ import annotations

import argparse
import csv
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote

import requests


PROJECT = "en.wikipedia.org"
AGENT = "user"
METRIC = "wikimedia_pageviews_daily"
UNIT = "views_per_day"
API_BASE = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article"
USER_AGENT = (
    "TrendScopePageviewsBot/1.0 "
    "(https://github.com/RUchiyo/TrendScope; educational project) "
    "requests"
)

# Article-level matches are preferred. A scope note explicitly identifies
# broader family/category pages so they are never mistaken for a SKU metric.
PAGE_TARGETS = (
    {
        "item": "Labubu",
        "article": "Labubu",
        "scope": "Страница темы Labubu; просмотры статьи не равны интересу к отдельной модели.",
    },
    {
        "item": "Pop It",
        "article": "Pop it",
        "scope": "Страница игрушки Pop it; просмотры статьи не являются продажами.",
    },
    {
        "item": "Spinner",
        "article": "Fidget spinner",
        "scope": "Страница категории fidget spinner, а не конкретного продавца или SKU.",
    },
    {
        "item": "Sonny Angel",
        "article": "Sonny Angel",
        "scope": "Страница бренда/линейки Sonny Angel; показатель не относится к конкретной серии.",
    },
    {
        "item": "Hot Wheels",
        "article": "Hot Wheels",
        "scope": "Страница бренда Hot Wheels; не отдельная модель автомобиля.",
    },
    {
        "item": "Beyblade X",
        "article": "Beyblade",
        "scope": "Страница франшизы Beyblade; это контекстный сигнал, не статистика линейки X.",
    },
    {
        "item": "NeeDoh Nice Cube",
        "article": "Stress ball",
        "scope": "Категорийный ориентир stress ball; не данные конкретной марки NeeDoh.",
    },
    {
        "item": "Tamagotchi",
        "article": "Tamagotchi",
        "scope": "Страница семейства Tamagotchi; просмотры не равны покупкам.",
    },
    {
        "item": "REDMI Buds 6 Play",
        "article": "Wireless earbud",
        "scope": "Категорийный ориентир wireless earbuds; не данные конкретной модели REDMI.",
    },
    {
        "item": "Xiaomi Smart Band 10",
        "article": "Activity tracker",
        "scope": "Категорийный ориентир activity tracker; не данные конкретной модели браслета.",
    },
)


def previous_complete_week(today: date | None = None) -> tuple[date, date]:
    """Return a completed Monday-Sunday week with an eight-day data lag."""
    current = today or date.today()
    safe_reference = current - timedelta(days=8)
    days_since_sunday = (safe_reference.weekday() + 1) % 7
    end = safe_reference - timedelta(days=days_since_sunday)
    return end - timedelta(days=6), end


def build_pageviews_url(article: str, start: date, end: date) -> str:
    """Build the official Wikimedia Analytics API URL."""
    encoded_article = quote(article.replace(" ", "_"), safe="")
    return (
        f"{API_BASE}/{PROJECT}/all-access/{AGENT}/{encoded_article}/daily/"
        f"{start:%Y%m%d}/{end:%Y%m%d}"
    )


def fetch_pageviews(
    article: str,
    start: date,
    end: date,
    *,
    request_get=requests.get,
) -> list[dict]:
    """Fetch one article sequentially; a 404 means no available series."""
    url = build_pageviews_url(article, start, end)
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }

    for attempt in range(3):
        response = request_get(url, headers=headers, timeout=(5, 25))
        if response.status_code == 404:
            return []
        if response.status_code == 429 or response.status_code >= 500:
            if attempt == 2:
                response.raise_for_status()
            retry_after = response.headers.get("Retry-After", "")
            try:
                delay = min(max(float(retry_after), 1.0), 30.0)
            except (TypeError, ValueError):
                delay = 2.0 * (attempt + 1)
            time.sleep(delay)
            continue

        response.raise_for_status()
        payload = response.json()
        items = payload.get("items")
        if not isinstance(items, list):
            raise ValueError(f"Wikimedia API вернул неожиданный ответ для {article}.")

        observations = []
        for entry in items:
            timestamp = str(entry.get("timestamp", ""))
            try:
                observed_at = datetime.strptime(timestamp[:8], "%Y%m%d").date()
                views = int(entry["views"])
            except (KeyError, TypeError, ValueError):
                continue
            if start <= observed_at <= end and views >= 0:
                observations.append({
                    "observed_at": observed_at.isoformat(),
                    "value": views,
                })
        return observations

    return []


def collect_rows(today: date | None = None) -> list[dict]:
    """Collect the latest safely completed week for all configured targets."""
    start, end = previous_complete_week(today)
    rows = []
    failures = []

    for index, target in enumerate(PAGE_TARGETS):
        try:
            observations = fetch_pageviews(target["article"], start, end)
        except requests.RequestException as error:
            failures.append(f"{target['article']}: {error}")
            print(f"Источник пропущен: {target['article']} — {error}")
            observations = []

        if not observations:
            print(
                f"Пропущено: {target['item']} — страница "
                f"'{target['article']}' не вернула наблюдений."
            )
        else:
            article_url = (
                "https://en.wikipedia.org/wiki/"
                + quote(target["article"].replace(" ", "_"), safe="")
            )
            source_name = f"Wikimedia Pageviews — enwiki — {target['article']}"
            description = (
                "Дневные просмотры страницы английской Википедии через официальный "
                "Wikimedia Analytics API. Это просмотры статьи, а не поисковые "
                "запросы Google, покупатели, продажи или складские остатки. "
                + target["scope"]
            )
            for observation in observations:
                rows.append({
                    "item": target["item"],
                    "metric": METRIC,
                    "value": observation["value"],
                    "unit": UNIT,
                    "observed_at": observation["observed_at"],
                    "source_name": source_name,
                    "source_url": article_url,
                    "description": description,
                })

        # Requests are sequential and deliberately spaced to avoid bursts.
        if index < len(PAGE_TARGETS) - 1:
            time.sleep(6.5)

    if not rows:
        raise RuntimeError(
            "Wikimedia не вернула ни одного наблюдения. Пустой CSV не создан."
        )
    return rows


def write_csv(rows: list[dict], output_path: str | Path) -> Path:
    """Write collected observations in the format used by the app importer."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = (
        "item", "metric", "value", "unit", "observed_at",
        "source_name", "source_url", "description",
    )
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Collect public Wikimedia page-view metrics for TrendScope."
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output CSV path. By default writes signals_YYYY-MM-DD.csv into weekly imports.",
    )
    args = parser.parse_args()

    start, end = previous_complete_week()
    output_path = args.output or (
        Path("data/imports/weekly") / f"signals_{end.isoformat()}.csv"
    )
    rows = collect_rows()
    path = write_csv(rows, output_path)
    if failures:
        print(f"Недоступные страницы ({len(failures)}): " + "; ".join(failures))
    print(
        f"Период: {start.isoformat()} — {end.isoformat()}; "
        f"строк: {len(rows)}; файл: {path}"
    )


if __name__ == "__main__":
    main()

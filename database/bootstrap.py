"""Подготовка базы данных при первом запуске приложения."""

from contextlib import closing
from pathlib import Path

from collectors.catalog_prices import import_catalog
from database.db import get_connection, initialize_database
from database.seed import CATALOG_PRODUCTS, seed_database


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_PRICES_PATH = (
    PROJECT_ROOT / "data" / "imports" / "real_offers_2026-12-15.csv"
)
ADDITIONAL_PRICES_PATH = (
    PROJECT_ROOT / "data" / "imports" / "real_offers_2026-12-19.csv"
)
WEEKLY_IMPORTS_DIR = PROJECT_ROOT / "data" / "imports" / "weekly"


def _missing_catalog_products():
    """Возвращает позиции каталога, которых пока нет в SQLite."""
    missing = []

    with closing(get_connection()) as connection:
        existing = {
            (row["item_name"], row["product_name"])
            for row in connection.execute(
                """
                SELECT ti.name AS item_name, p.name AS product_name
                FROM tracked_items ti
                JOIN products p ON p.tracked_item_id = ti.id
                """
            ).fetchall()
        }

    for product in CATALOG_PRODUCTS:
        if (product["item"], product["name"]) not in existing:
            missing.append(product)

    return missing


def _price_observations_count():
    with closing(get_connection()) as connection:
        return connection.execute(
            "SELECT COUNT(*) FROM price_observations"
        ).fetchone()[0]


def _remove_data_without_reuse_basis():
    """Удаляет записи с явно ограниченным повторным использованием.

    Удаляются старые Ozon-снимки, а также записи DNS и «Золотого Яблока»,
    чьи правила ограничивают копирование материалов сайтов. Из сторонних
    обзоров также удаляются показатели без ясного основания для перепубликации.
    """
    with closing(get_connection()) as connection:
        with connection:
            restricted_offers = connection.execute(
                """
                DELETE FROM offers
                WHERE id IN (
                    SELECT o.id
                    FROM offers o
                    LEFT JOIN sources s ON s.id = o.source_id
                    WHERE LOWER(COALESCE(s.name, '')) LIKE '%ozon%'
                       OR LOWER(COALESCE(s.url, '')) LIKE '%ozon.ru%'
                       OR LOWER(COALESCE(o.url, '')) LIKE '%ozon.ru%'
                       OR LOWER(COALESCE(s.name, '')) LIKE '%dns%'
                       OR LOWER(COALESCE(s.url, '')) LIKE '%dns-shop.ru%'
                       OR LOWER(COALESCE(o.url, '')) LIKE '%dns-shop.ru%'
                       OR LOWER(COALESCE(s.name, '')) LIKE '%золотое яблоко%'
                       OR LOWER(COALESCE(s.name, '')) LIKE '%gold apple%'
                       OR LOWER(COALESCE(s.url, '')) LIKE '%goldapple.ru%'
                       OR LOWER(COALESCE(o.url, '')) LIKE '%goldapple.ru%'
                )
                """
            ).rowcount
            retired_signals = connection.execute(
                """
                DELETE FROM popularity_observations
                WHERE metric NOT IN (
                    'interest_index',
                    'illustrative_interest_index',
                    'wikimedia_pageviews_weekly'
                )
                """
            ).rowcount
    return {
        "restricted_offers_removed": max(restricted_offers, 0),
        "retired_market_signals_removed": max(retired_signals, 0),
    }


def ensure_database_ready():
    """Создаёт схему, каталог и стартовые цены для чистой установки.

    Функция безопасна для повторных вызовов при перезапусках Streamlit:
    каталог обновляется только при отсутствии ожидаемых моделей, а sample
    импортируется только в пустую таблицу наблюдений цен. Существующие
    пользовательские цены и данные Google Trends не перезаписываются.
    """
    initialize_database()
    removed_data = _remove_data_without_reuse_basis()

    missing = _missing_catalog_products()
    if missing:
        seed_database()

    imported_prices = 0
    if _price_observations_count() == 0 and SAMPLE_PRICES_PATH.is_file():
        stats = import_catalog(SAMPLE_PRICES_PATH)
        imported_prices += stats["prices_inserted"]

    # Новые проверенные предложения импортируются и в уже существующие базы.
    # Повторные запуски безопасны: совпадающие наблюдения пропускаются.
    if ADDITIONAL_PRICES_PATH.is_file():
        stats = import_catalog(ADDITIONAL_PRICES_PATH)
        imported_prices += stats["prices_inserted"]

    # Файлы Google Trends, добавленные в weekly/, импортируются автоматически
    # при запуске приложения. Повторный импорт тех же точек безопасен.
    from collectors.google_trends import import_google_trends

    weekly_google_trends_imported = 0
    weekly_prices_imported = 0
    weekly_wikimedia_imported = 0
    if WEEKLY_IMPORTS_DIR.is_dir():
        for csv_path in sorted(WEEKLY_IMPORTS_DIR.glob("google_trends_*.csv")):
            inserted, skipped, total = import_google_trends(
                csv_path, prepare_database=False
            )
            weekly_google_trends_imported += inserted

        for csv_path in sorted(WEEKLY_IMPORTS_DIR.glob("prices_*.csv")):
            stats = import_catalog(csv_path)
            weekly_prices_imported += stats["prices_inserted"]

        from collectors.wikimedia_pageviews import import_wikimedia_pageviews

        for csv_path in sorted(WEEKLY_IMPORTS_DIR.glob("wikimedia_pageviews_*.csv")):
            stats = import_wikimedia_pageviews(csv_path)
            weekly_wikimedia_imported += stats["inserted"]

    from database.showcase import ensure_showcase_demo_data

    showcase_demo = ensure_showcase_demo_data()

    return {
        "weekly_google_trends_imported": weekly_google_trends_imported,
        "weekly_prices_imported": weekly_prices_imported,
        "weekly_wikimedia_imported": weekly_wikimedia_imported,
        "showcase_demo_observations_inserted": showcase_demo["inserted"],
        "catalog_models_missing_before_seed": len(missing),
        "prices_imported": imported_prices,
        **removed_data,
        "price_observations": _price_observations_count(),
    }

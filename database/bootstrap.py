"""Подготовка базы данных при первом запуске приложения."""

from contextlib import closing
from pathlib import Path

from collectors.catalog_prices import import_catalog
from collectors.public_market_signals import import_public_market_signals
from database.db import get_connection, initialize_database
from database.seed import CATALOG_PRODUCTS, seed_database


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_PRICES_PATH = (
    PROJECT_ROOT / "data" / "imports" / "real_offers_2026-12-15.csv"
)
ADDITIONAL_PRICES_PATH = (
    PROJECT_ROOT / "data" / "imports" / "real_offers_2026-12-19.csv"
)
PUBLIC_MARKET_SIGNALS_PATH = (
    PROJECT_ROOT / "data" / "imports" / "public_market_signals_2026-12-19.csv"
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


def ensure_database_ready():
    """Создаёт схему, каталог и стартовые цены для чистой установки.

    Функция безопасна для повторных вызовов при перезапусках Streamlit:
    каталог обновляется только при отсутствии ожидаемых моделей, а sample
    импортируется только в пустую таблицу наблюдений цен. Существующие
    пользовательские цены и данные Google Trends не перезаписываются.
    """
    initialize_database()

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

    market_signals_imported = 0
    if PUBLIC_MARKET_SIGNALS_PATH.is_file():
        stats = import_public_market_signals(PUBLIC_MARKET_SIGNALS_PATH)
        market_signals_imported = stats["inserted"]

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
        "market_signals_imported": market_signals_imported,
        "price_observations": _price_observations_count(),
    }

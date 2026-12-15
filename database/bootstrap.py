"""Подготовка базы данных при первом запуске приложения."""

from pathlib import Path

from collectors.catalog_prices import import_catalog
from database.db import get_connection, initialize_database
from database.seed import CATALOG_PRODUCTS, seed_database


PROJECT_ROOT = Path(__file__).resolve().parent
SAMPLE_PRICES_PATH = (
    PROJECT_ROOT / "data" / "imports" / "real_offers_2026-12-15.csv"
)


def _missing_catalog_products():
    """Возвращает позиции каталога, которых пока нет в SQLite."""
    missing = []

    with get_connection() as connection:
        for product in CATALOG_PRODUCTS:
            row = connection.execute(
                """
                SELECT 1
                FROM tracked_items ti
                JOIN products p ON p.tracked_item_id = ti.id
                WHERE ti.name = ? AND p.name = ?
                LIMIT 1
                """,
                (product["item"], product["name"]),
            ).fetchone()
            if row is None:
                missing.append(product)

    return missing


def _price_observations_count():
    with get_connection() as connection:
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
        imported_prices = stats["prices_inserted"]

    return {
        "catalog_models_missing_before_seed": len(missing),
        "prices_imported": imported_prices,
        "price_observations": _price_observations_count(),
    }

"""Подготовка базы данных при первом запуске приложения."""

from contextlib import closing
from pathlib import Path

from database.db import get_connection, initialize_database
from database.seed import CATALOG_PRODUCTS, seed_database


PROJECT_ROOT = Path(__file__).resolve().parents[1]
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


# The public demonstration has no source with an explicit re-publication licence.
# Add a host only after reviewing its current terms and recording the permission.
APPROVED_PRICE_SOURCE_HOSTS = ()


def _remove_unapproved_price_offers():
    """Remove legacy price offers until their source has an approved reuse basis."""
    with closing(get_connection()) as connection:
        with connection:
            if APPROVED_PRICE_SOURCE_HOSTS:
                clauses = []
                params = []
                for host in APPROVED_PRICE_SOURCE_HOSTS:
                    clauses.append(
                        "(LOWER(COALESCE(o.url, '')) LIKE ? "
                        "AND LOWER(COALESCE(s.url, '')) LIKE ?)"
                    )
                    pattern = f"%://%{host}/%"
                    params.extend((pattern, pattern))
                where_clause = " OR ".join(clauses)
                deleted = connection.execute(
                    f"""
                    DELETE FROM offers
                    WHERE id IN (
                        SELECT o.id
                        FROM offers o
                        JOIN sources s ON s.id = o.source_id
                        WHERE NOT ({where_clause})
                    )
                    """,
                    params,
                ).rowcount
            else:
                deleted = connection.execute("DELETE FROM offers").rowcount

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
        "unapproved_offers_removed": max(deleted, 0),
        "retired_market_signals_removed": max(retired_signals, 0),
    }


def ensure_database_ready():
    """Создаёт каталог и импортирует только поддерживаемые ряды.

    Публичная сборка не публикует ценовые снимки, пока для источника не
    подтверждены условия повторного использования или официальный лицензированный
    API. Ручной импорт CSV/XLSX остаётся доступен для собственных и лицензированных
    данных вне стандартного запуска публичной демонстрации.
    """
    initialize_database()
    removed_data = _remove_unapproved_price_offers()

    missing = _missing_catalog_products()
    if missing:
        seed_database()

    from collectors.google_trends import import_google_trends

    weekly_google_trends_imported = 0
    weekly_wikimedia_imported = 0
    if WEEKLY_IMPORTS_DIR.is_dir():
        for csv_path in sorted(WEEKLY_IMPORTS_DIR.glob("google_trends_*.csv")):
            inserted, skipped, total = import_google_trends(
                csv_path, prepare_database=False
            )
            weekly_google_trends_imported += inserted

        from collectors.wikimedia_pageviews import import_wikimedia_pageviews

        for csv_path in sorted(WEEKLY_IMPORTS_DIR.glob("wikimedia_pageviews_*.csv")):
            stats = import_wikimedia_pageviews(csv_path)
            weekly_wikimedia_imported += stats["inserted"]

    from database.showcase import ensure_showcase_demo_data

    showcase_demo = ensure_showcase_demo_data()

    return {
        "weekly_google_trends_imported": weekly_google_trends_imported,
        "weekly_wikimedia_imported": weekly_wikimedia_imported,
        "showcase_demo_observations_inserted": showcase_demo["inserted"],
        "catalog_models_missing_before_seed": len(missing),
        **removed_data,
        "price_observations": _price_observations_count(),
    }

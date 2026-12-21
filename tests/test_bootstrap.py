"""Проверки автоматической подготовки публичной базы приложения."""

import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from database.bootstrap import ensure_database_ready
from database.db import get_connection


class DatabaseBootstrapTests(unittest.TestCase):
    def test_bootstrap_initializes_catalog_without_unlicensed_price_snapshots(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope.db"

            with patch("database.db.DB_PATH", temporary_db):
                first = ensure_database_ready()
                with closing(get_connection()) as connection:
                    counts = {
                        table: connection.execute(
                            f"SELECT COUNT(*) FROM {table}"
                        ).fetchone()[0]
                        for table in (
                            "tracked_items",
                            "products",
                            "offers",
                            "price_observations",
                            "popularity_observations",
                        )
                    }

                self.assertEqual(counts["tracked_items"], 60)
                self.assertEqual(counts["products"], 77)
                self.assertEqual(counts["offers"], 0)
                self.assertEqual(counts["price_observations"], 0)
                self.assertEqual(counts["popularity_observations"], 60 * 262)
                self.assertEqual(first["price_observations"], 0)
                self.assertEqual(first["unapproved_offers_removed"], 0)

                second = ensure_database_ready()
                with closing(get_connection()) as connection:
                    repeated_counts = {
                        table: connection.execute(
                            f"SELECT COUNT(*) FROM {table}"
                        ).fetchone()[0]
                        for table in counts
                    }

                self.assertEqual(repeated_counts, counts)
                self.assertEqual(second["unapproved_offers_removed"], 0)

    def test_bootstrap_removes_legacy_price_offers_without_reuse_permission(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "legacy-data.db"

            with patch("database.db.DB_PATH", temporary_db):
                ensure_database_ready()
                with closing(get_connection()) as connection:
                    product = connection.execute(
                        """
                        SELECT p.id, p.tracked_item_id
                        FROM products p
                        JOIN tracked_items ti ON ti.id = p.tracked_item_id
                        WHERE ti.name = 'Labubu'
                        LIMIT 1
                        """
                    ).fetchone()
                    restricted_sources = [
                        ("Pop Mart US", "https://www.popmart.com/us/products/675/example",
                         "legacy-popmart-offer"),
                        ("Schylling US", "https://schylling.com/product/example/",
                         "legacy-schylling-offer"),
                        ("Wildberries", "https://www.wildberries.ru/catalog/1/detail.aspx",
                         "legacy-wb-offer"),
                        ("DNS", "https://www.dns-shop.ru/product/example/",
                         "legacy-dns-offer"),
                        ("Retailer", "https://shop.example.org/product/1",
                         "legacy-retailer-offer"),
                    ]
                    for source_name, source_url, external_id in restricted_sources:
                        source_id = connection.execute(
                            "INSERT INTO sources (name, url) VALUES (?, ?)",
                            (source_name, source_url),
                        ).lastrowid
                        offer_id = connection.execute(
                            """
                            INSERT INTO offers
                                (product_id, source_id, external_id, seller, variant, url)
                            VALUES (?, ?, ?, ?, ?, ?)
                            """,
                            (
                                product["id"], source_id, external_id,
                                source_name, "variant", source_url,
                            ),
                        ).lastrowid
                        connection.execute(
                            """
                            INSERT INTO price_observations
                                (offer_id, price, currency, observed_at)
                            VALUES (?, ?, ?, ?)
                            """,
                            (offer_id, 100, "USD", "2026-12-19"),
                        )

                    unsupported_source_id = connection.execute(
                        "INSERT INTO sources (name, url) VALUES (?, ?)",
                        ("RBC market review", "https://www.rbc.ru/"),
                    ).lastrowid
                    connection.execute(
                        """
                        INSERT INTO popularity_observations
                            (tracked_item_id, product_id, source_id, metric, value, unit, observed_at)
                        VALUES (?, NULL, ?, ?, ?, ?, ?)
                        """,
                        (
                            product["tracked_item_id"], unsupported_source_id,
                            "avito_twilight_figures_sales_growth_factor",
                            8, "раз", "2026-08-31",
                        ),
                    )
                    connection.commit()

                cleanup = ensure_database_ready()
                with closing(get_connection()) as connection:
                    offer_count = connection.execute(
                        "SELECT COUNT(*) FROM offers"
                    ).fetchone()[0]
                    price_count = connection.execute(
                        "SELECT COUNT(*) FROM price_observations"
                    ).fetchone()[0]
                    unsupported_metrics = connection.execute(
                        """
                        SELECT COUNT(*)
                        FROM popularity_observations
                        WHERE metric = 'avito_twilight_figures_sales_growth_factor'
                        """
                    ).fetchone()[0]

                self.assertEqual(cleanup["unapproved_offers_removed"], 5)
                self.assertEqual(cleanup["retired_market_signals_removed"], 1)
                self.assertEqual(offer_count, 0)
                self.assertEqual(price_count, 0)
                self.assertEqual(unsupported_metrics, 0)

    def test_bootstrap_preserves_supported_popularity_series(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "supported-data.db"

            with patch("database.db.DB_PATH", temporary_db):
                ensure_database_ready()
                with closing(get_connection()) as connection:
                    before = connection.execute(
                        """
                        SELECT COUNT(*) FROM popularity_observations
                        WHERE metric = 'illustrative_interest_index'
                        """
                    ).fetchone()[0]

                result = ensure_database_ready()
                with closing(get_connection()) as connection:
                    after = connection.execute(
                        """
                        SELECT COUNT(*) FROM popularity_observations
                        WHERE metric = 'illustrative_interest_index'
                        """
                    ).fetchone()[0]

                self.assertEqual(before, 60 * 262)
                self.assertEqual(after, before)
                self.assertEqual(result["retired_market_signals_removed"], 0)


if __name__ == "__main__":
    unittest.main()

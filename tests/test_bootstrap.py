"""Проверки автоматической подготовки базы приложения."""

import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from database.bootstrap import ensure_database_ready
from database.db import get_connection


class DatabaseBootstrapTests(unittest.TestCase):
    def test_bootstrap_initializes_catalog_and_sample_prices_once(self):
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
                    currencies = {
                        row["currency"]
                        for row in connection.execute(
                            "SELECT DISTINCT currency FROM price_observations"
                        )
                    }
                    sample_products = connection.execute(
                        """
                        SELECT COUNT(DISTINCT p.name)
                        FROM products p
                        JOIN offers o ON o.product_id = p.id
                        JOIN price_observations po ON po.offer_id = o.id
                        """
                    ).fetchone()[0]

                self.assertEqual(counts["tracked_items"], 60)
                self.assertEqual(currencies, {"USD", "RUB"})
                self.assertEqual(sample_products, 29)
                self.assertEqual(counts["products"], 77)
                self.assertEqual(counts["offers"], 38)
                self.assertEqual(counts["price_observations"], 38)
                self.assertEqual(counts["popularity_observations"], 60 * 262)
                self.assertEqual(first["prices_imported"], 38)

                second = ensure_database_ready()
                with closing(get_connection()) as connection:
                    repeated_counts = {
                        table: connection.execute(
                            f"SELECT COUNT(*) FROM {table}"
                        ).fetchone()[0]
                        for table in counts
                    }

                self.assertEqual(repeated_counts, counts)
                self.assertEqual(second["prices_imported"], 0)


    def test_existing_database_receives_new_price_snapshot(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope-legacy.db"
            additional_path = (
                Path(__file__).resolve().parent.parent
                / "data" / "imports" / "real_offers_2026-12-19.csv"
            )

            with patch("database.db.DB_PATH", temporary_db):
                with patch(
                    "database.bootstrap.ADDITIONAL_PRICES_PATH",
                    Path(temporary_directory) / "not-yet-added.csv",
                ):
                    initial = ensure_database_ready()
                self.assertEqual(initial["prices_imported"], 6)

                upgraded = ensure_database_ready()
                self.assertEqual(upgraded["prices_imported"], 32)

                with closing(get_connection()) as connection:
                    total = connection.execute(
                        "SELECT COUNT(*) FROM price_observations"
                    ).fetchone()[0]
                self.assertEqual(total, 38)

    def test_bootstrap_removes_legacy_ozon_and_unapproved_public_signals(self):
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
                    ozon_source_id = connection.execute(
                        "INSERT INTO sources (name, url) VALUES (?, ?)",
                        ("Ozon", "https://www.ozon.ru/"),
                    ).lastrowid
                    restricted_sources = [
                        (ozon_source_id, "legacy-ozon-offer", "Ozon seller", "Single Capsule",
                         "https://www.ozon.ru/product/example/"),
                        (
                            connection.execute(
                                "INSERT INTO sources (name, url) VALUES (?, ?)",
                                ("DNS", "https://www.dns-shop.ru/"),
                            ).lastrowid,
                            "legacy-dns-offer", "DNS seller", "Black",
                            "https://www.dns-shop.ru/product/example/",
                        ),
                        (
                            connection.execute(
                                "INSERT INTO sources (name, url) VALUES (?, ?)",
                                ("Золотое Яблоко", "https://goldapple.ru/"),
                            ).lastrowid,
                            "legacy-goldapple-offer", "Gold Apple", "Gen 1",
                            "https://goldapple.ru/product/example/",
                        ),
                    ]
                    for source_id, external_id, seller, variant, url in restricted_sources:
                        offer_id = connection.execute(
                            """
                            INSERT INTO offers
                                (product_id, source_id, external_id, seller, variant, url)
                            VALUES (?, ?, ?, ?, ?, ?)
                            """,
                            (product["id"], source_id, external_id, seller, variant, url),
                        ).lastrowid
                        connection.execute(
                            """
                            INSERT INTO price_observations (offer_id, price, currency, observed_at)
                            VALUES (?, ?, ?, ?)
                            """,
                            (offer_id, 1318, "RUB", "2026-12-19"),
                        )
                    third_party_source_id = connection.execute(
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
                            product["tracked_item_id"], third_party_source_id,
                            "avito_twilight_figures_sales_growth_factor",
                            8, "раз", "2026-08-31",
                        ),
                    )
                    connection.commit()

                cleanup = ensure_database_ready()
                with closing(get_connection()) as connection:
                    restricted_offers = connection.execute(
                        """
                        SELECT COUNT(*)
                        FROM offers o
                        JOIN sources s ON s.id = o.source_id
                        WHERE LOWER(s.name) LIKE '%ozon%'
                           OR LOWER(s.name) LIKE '%dns%'
                           OR LOWER(s.name) LIKE '%золотое яблоко%'
                        """
                    ).fetchone()[0]
                    unapproved_metrics = connection.execute(
                        """
                        SELECT COUNT(*)
                        FROM popularity_observations
                        WHERE metric = 'avito_twilight_figures_sales_growth_factor'
                        """
                    ).fetchone()[0]
                    total_prices = connection.execute(
                        "SELECT COUNT(*) FROM price_observations"
                    ).fetchone()[0]

                self.assertEqual(cleanup["restricted_offers_removed"], 3)
                self.assertEqual(cleanup["retired_market_signals_removed"], 1)
                self.assertEqual(restricted_offers, 0)
                self.assertEqual(unapproved_metrics, 0)
                self.assertEqual(total_prices, 38)

    def test_bootstrap_does_not_replace_existing_prices(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope.db"

            with patch("database.db.DB_PATH", temporary_db):
                first = ensure_database_ready()
                self.assertEqual(first["prices_imported"], 42)

                with closing(get_connection()) as connection:
                    connection.execute(
                        """
                        UPDATE price_observations
                        SET price = 7.25
                        WHERE id = (
                            SELECT MIN(id) FROM price_observations
                        )
                        """
                    )
                    connection.commit()

                second = ensure_database_ready()
                with closing(get_connection()) as connection:
                    preserved = connection.execute(
                        "SELECT price FROM price_observations ORDER BY id LIMIT 1"
                    ).fetchone()[0]

                self.assertEqual(second["prices_imported"], 0)
                self.assertEqual(preserved, 7.25)


if __name__ == "__main__":
    unittest.main()

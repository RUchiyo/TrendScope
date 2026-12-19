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
                self.assertEqual(sample_products, 17)
                self.assertEqual(counts["products"], 62)
                self.assertEqual(counts["offers"], 22)
                self.assertEqual(counts["price_observations"], 22)
                self.assertEqual(counts["popularity_observations"], 60 * 262)
                self.assertEqual(first["prices_imported"], 22)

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

    def test_bootstrap_does_not_replace_existing_prices(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope.db"

            with patch("database.db.DB_PATH", temporary_db):
                first = ensure_database_ready()
                self.assertEqual(first["prices_imported"], 22)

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

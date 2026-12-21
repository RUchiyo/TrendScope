"""Tests for the isolated ten-product demonstration series."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.bootstrap import ensure_database_ready
from database.db import get_connection
from database.showcase import (
    DEMO_WEEKS,
    SHOWCASE_PRODUCTS,
    ensure_showcase_demo_data,
    get_demo_observations,
)


class ShowcaseDemoTests(unittest.TestCase):
    def test_ten_products_have_three_separate_26_week_demo_series(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "showcase.db"
            with patch("database.db.DB_PATH", database_path):
                ensure_database_ready()
                connection = get_connection()
                try:
                    self.assertEqual(len(SHOWCASE_PRODUCTS), 10)
                    for spec in SHOWCASE_PRODUCTS:
                        product = connection.execute(
                            """
                            SELECT p.id
                            FROM products p
                            JOIN tracked_items ti ON ti.id = p.tracked_item_id
                            WHERE ti.name = ? AND p.name = ?
                            """,
                            (spec["item"], spec["name"]),
                        ).fetchone()
                        self.assertIsNotNone(product, spec["item"])
                        price_rows = get_demo_observations(
                            product["id"], "demo_price"
                        )
                        self.assertEqual(len(price_rows), DEMO_WEEKS)
                        counts = {
                            row["metric"]: row["total"]
                            for row in connection.execute(
                                """
                                SELECT metric, COUNT(*) AS total
                                FROM product_demo_observations
                                WHERE product_id = ?
                                GROUP BY metric
                                """,
                                (product["id"],),
                            ).fetchall()
                        }
                        self.assertEqual(
                            counts,
                            {
                                "demo_price": DEMO_WEEKS,
                                "demo_interest": DEMO_WEEKS,
                                "demo_offers": DEMO_WEEKS,
                            },
                        )
                finally:
                    connection.close()

                result = ensure_showcase_demo_data()
                self.assertEqual(result["inserted"], 0)

    def test_demo_values_are_separate_from_real_price_observations(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "showcase.db"
            with patch("database.db.DB_PATH", database_path):
                ensure_database_ready()
                connection = get_connection()
                try:
                    demo_count = connection.execute(
                        "SELECT COUNT(*) FROM product_demo_observations"
                    ).fetchone()[0]
                    self.assertEqual(demo_count, 10 * DEMO_WEEKS * 3)
                    demo_product_count = connection.execute(
                        "SELECT COUNT(DISTINCT product_id) FROM product_demo_observations"
                    ).fetchone()[0]
                    self.assertEqual(demo_product_count, 10)
                finally:
                    connection.close()


if __name__ == "__main__":
    unittest.main()

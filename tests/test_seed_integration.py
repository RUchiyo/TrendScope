import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from database.db import get_connection
from database.seed import CATALOG_PRODUCTS, seed_database


class SeedDatabaseIntegrationTests(unittest.TestCase):
    def test_seed_creates_catalog_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope-test.db"

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()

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
                            "sources",
                        )
                    }

                    products_with_official_page = connection.execute(
                        """
                        SELECT COUNT(*) FROM products
                        WHERE official_url IS NOT NULL
                            AND brand IS NOT NULL
                        """
                    ).fetchone()[0]

                self.assertEqual(counts["tracked_items"], 60)
                self.assertEqual(counts["products"], len(CATALOG_PRODUCTS))
                self.assertEqual(counts["offers"], 0)
                self.assertEqual(counts["price_observations"], 0)
                self.assertEqual(counts["popularity_observations"], 60 * 262)
                self.assertEqual(counts["sources"], 1)
                self.assertEqual(products_with_official_page, len(CATALOG_PRODUCTS))

                # Повторный запуск не должен создавать дубликаты.
                seed_database()

                with closing(get_connection()) as connection:
                    repeated_counts = {
                        table: connection.execute(
                            f"SELECT COUNT(*) FROM {table}"
                        ).fetchone()[0]
                        for table in counts
                    }

                self.assertEqual(repeated_counts, counts)


if __name__ == "__main__":
    unittest.main()

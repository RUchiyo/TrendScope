import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from database.db import get_connection
from database.seed import seed_database


class SeedDatabaseIntegrationTests(unittest.TestCase):
    def test_seed_creates_thirty_models_and_is_idempotent(self):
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

                self.assertEqual(counts["tracked_items"], 30)
                self.assertEqual(counts["products"], 30)
                self.assertEqual(counts["offers"], 60)
                self.assertEqual(counts["price_observations"], 180)
                self.assertEqual(counts["popularity_observations"], 30 * 262)
                self.assertEqual(counts["sources"], 2)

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

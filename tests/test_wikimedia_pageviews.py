"""Tests for importing public Wikimedia pageview observations."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from collectors.wikimedia_pageviews import import_wikimedia_pageviews
from database.bootstrap import ensure_database_ready
from database.db import get_connection


class WikimediaPageviewImportTests(unittest.TestCase):
    def test_import_is_idempotent_and_keeps_source_metric_separate(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "wikimedia.db"
            csv_path = Path(directory) / "wikimedia.csv"
            csv_path.write_text(
                "item,page_title,value,unit,observed_at\n"
                "Labubu,Labubu,12500,pageviews_per_week,2026-12-07\n",
                encoding="utf-8",
            )
            with patch("database.db.DB_PATH", database_path):
                ensure_database_ready()
                first = import_wikimedia_pageviews(csv_path)
                second = import_wikimedia_pageviews(csv_path)
                self.assertEqual(first["inserted"], 1)
                self.assertEqual(second["inserted"], 0)
                self.assertEqual(second["skipped"], 1)

                connection = get_connection()
                try:
                    row = connection.execute(
                        """
                        SELECT po.metric, po.value, po.unit, s.name
                        FROM popularity_observations po
                        JOIN tracked_items ti ON ti.id = po.tracked_item_id
                        JOIN sources s ON s.id = po.source_id
                        WHERE ti.name = 'Labubu'
                          AND po.metric = 'wikimedia_pageviews_weekly'
                        """
                    ).fetchone()
                    self.assertIsNotNone(row)
                    self.assertEqual(row["value"], 12500)
                    self.assertEqual(row["unit"], "pageviews_per_week")
                    self.assertIn("Wikimedia Pageviews", row["name"])
                finally:
                    connection.close()


if __name__ == "__main__":
    unittest.main()

import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from collectors.google_trends import import_google_trends, read_csv_file
from database.db import get_connection


class GoogleTrendsCsvTests(unittest.TestCase):
    def write_csv(self, text):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        path = Path(temporary_directory.name) / "trends.csv"
        path.write_text(text, encoding="utf-8-sig")
        return path

    def test_reads_google_trends_export_with_metadata_rows(self):
        path = self.write_csv(
            "Категория: Все категории\n"
            "\n"
            "Неделя,Labubu: (Россия),Pop It: (Россия)\n"
            "2026-01-04,25,0\n"
            "2026-01-11,30,10\n"
        )

        item_names, observations = read_csv_file(path)

        self.assertEqual(item_names, ["Labubu", "Pop It"])
        self.assertEqual(len(observations), 4)
        self.assertEqual(observations[0]["observed_at"], "2026-01-04")
        self.assertEqual(observations[0]["value"], 25.0)

    def test_rejects_values_outside_zero_to_one_hundred(self):
        path = self.write_csv(
            "Категория: Все категории\n"
            "\n"
            "Неделя,Labubu: (Россия)\n"
            "2026-01-04,101\n"
        )

        with self.assertRaises(ValueError):
            read_csv_file(path)

    def test_rejects_repeated_item_date(self):
        path = self.write_csv(
            "Категория: Все категории\n"
            "\n"
            "Неделя,Labubu: (Россия)\n"
            "2026-01-04,20\n"
            "2026-01-04,30\n"
        )

        with self.assertRaises(ValueError):
            read_csv_file(path)

    def test_rejects_non_russian_region(self):
        path = self.write_csv(
            "Категория: Все категории\n"
            "\n"
            "Неделя,Labubu: (United States)\n"
            "2026-01-04,20\n"
        )

        with self.assertRaisesRegex(ValueError, "регион Россия"):
            read_csv_file(path)

    def test_rejects_non_all_categories_export(self):
        path = self.write_csv(
            "Категория: Красота и здоровье\n"
            "\n"
            "Неделя,Labubu: (Россия)\n"
            "2026-01-04,20\n"
        )

        with self.assertRaisesRegex(ValueError, "Все категории"):
            read_csv_file(path)

    def test_import_is_idempotent_and_rejects_conflicting_values(self):
        csv_text = (
            "Категория: Все категории\n"
            "\n"
            "Неделя,Labubu: (Россия),Pop It: (Россия)\n"
            "2026-01-04,25,0\n"
            "2026-01-11,30,10\n"
        )
        path = self.write_csv(csv_text)
        changed_path = self.write_csv(
            csv_text.replace("2026-01-11,30,10", "2026-01-11,35,10")
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope.db"

            with patch("database.db.DB_PATH", temporary_db):
                first = import_google_trends(path)
                self.assertEqual(first, (4, 0, 4))

                repeated = import_google_trends(path)
                self.assertEqual(repeated, (0, 4, 4))

                with self.assertRaisesRegex(ValueError, "другое значение"):
                    import_google_trends(changed_path)

                with closing(get_connection()) as connection:
                    values = connection.execute(
                        """
                        SELECT ti.name, po.observed_at, po.value
                        FROM popularity_observations po
                        JOIN tracked_items ti ON ti.id = po.tracked_item_id
                        JOIN sources s ON s.id = po.source_id
                        WHERE s.name LIKE 'Google Trends — Россия — 2026-01-04%'
                            AND po.metric = 'interest_index'
                        ORDER BY ti.name, po.observed_at
                        """
                    ).fetchall()

                self.assertEqual(len(values), 4)
                self.assertIn(
                    ("Labubu", "2026-01-11", 30.0),
                    [(row["name"], row["observed_at"], row["value"]) for row in values],
                )

    def test_rejects_unknown_header(self):
        path = self.write_csv(
            "Something,Labubu\n"
            "2026-01-04,20\n"
        )

        with self.assertRaises(ValueError):
            read_csv_file(path)


if __name__ == "__main__":
    unittest.main()

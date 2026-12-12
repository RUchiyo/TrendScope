import tempfile
import unittest
from pathlib import Path

from collectors.google_trends import read_csv_file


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
            "Неделя,Labubu: (Россия)\n"
            "2026-01-04,101\n"
        )

        with self.assertRaises(ValueError):
            read_csv_file(path)

    def test_rejects_repeated_item_date(self):
        path = self.write_csv(
            "Неделя,Labubu: (Россия)\n"
            "2026-01-04,20\n"
            "2026-01-04,30\n"
        )

        with self.assertRaises(ValueError):
            read_csv_file(path)

    def test_rejects_unknown_header(self):
        path = self.write_csv(
            "Something,Labubu\n"
            "2026-01-04,20\n"
        )

        with self.assertRaises(ValueError):
            read_csv_file(path)


if __name__ == "__main__":
    unittest.main()

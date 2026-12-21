import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from collectors.public_market_signals import import_public_market_signals
from database.db import get_connection
from popularity import SUPPORTED_METRICS, has_multiple_observation_dates


class PublicMarketSignalsTests(unittest.TestCase):
    def test_single_sales_snapshot_is_not_mistaken_for_a_time_series(self):
        self.assertFalse(
            has_multiple_observation_dates([
                {"observed_at": "2026-08-31", "value": 4},
            ])
        )

    def test_sales_observations_on_different_dates_can_be_plotted_as_a_series(self):
        self.assertTrue(
            has_multiple_observation_dates([
                {"observed_at": "2026-08-31", "value": 4},
                {"observed_at": "2026-09-30", "value": 5},
            ])
        )

    def test_barbie_is_not_included_as_a_standalone_comparison_series(self):
        self.assertNotIn("avito_barbie_sales_growth_factor", SUPPORTED_METRICS)

    def test_import_is_idempotent_and_keeps_metric_units_separate(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            db_path = root / "signals.db"
            csv_path = root / "signals.csv"
            rows = [
                ["item", "metric", "value", "unit", "observed_at", "source_name", "source_url", "description"],
                ["Антистресс-пельмень", "wordstat_queries_monthly", "60000", "запросов/месяц", "2026-07-13", "Wordstat test", "https://example.org/wordstat", "Тестовый источник."],
                ["Антистресс-пельмень", "ozon_search_users_weekly", "30000", "пользователей/неделю", "2026-07-15", "Ozon test", "https://example.org/ozon", "Тестовый источник."],
            ]
            with open(csv_path, "w", encoding="utf-8", newline="") as file:
                csv.writer(file).writerows(rows)

            with patch("database.db.DB_PATH", db_path):
                first = import_public_market_signals(csv_path)
                second = import_public_market_signals(csv_path)
                self.assertEqual(first["inserted"], 2)
                self.assertEqual(second["inserted"], 0)
                self.assertEqual(second["skipped"], 2)

                with get_connection() as connection:
                    stored = connection.execute(
                        "SELECT metric, value, unit FROM popularity_observations ORDER BY metric"
                    ).fetchall()
                self.assertEqual(
                    [(row["metric"], row["value"], row["unit"]) for row in stored],
                    [
                        ("ozon_search_users_weekly", 30000.0, "пользователей/неделю"),
                        ("wordstat_queries_monthly", 60000.0, "запросов/месяц"),
                    ],
                )


if __name__ == "__main__":
    unittest.main()

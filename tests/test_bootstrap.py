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

                self.assertEqual(counts["tracked_items"], 70)
                self.assertEqual(currencies, {"USD", "RUB"})
                self.assertEqual(sample_products, 39)
                self.assertEqual(counts["products"], 77)
                self.assertEqual(counts["offers"], 64)
                self.assertEqual(counts["price_observations"], 284)
                self.assertEqual(counts["popularity_observations"], 60 * 262 + 12)
                self.assertEqual(first["prices_imported"], 44)
                self.assertEqual(first["market_signals_imported"], 12)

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
                self.assertEqual(second["market_signals_imported"], 0)


    def test_existing_database_receives_new_price_snapshot(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope-legacy.db"
            additional_path = Path(__file__).resolve().parent.parent / "data" / "imports" / "real_offers_2026-12-19.csv"

            with patch("database.db.DB_PATH", temporary_db):
                # Имитируем базу, созданную старой версией приложения:
                # в ней есть исходные шесть цен, но ещё нет нового снимка.
                with patch(
                    "database.bootstrap.ADDITIONAL_PRICES_PATH",
                    Path(temporary_directory) / "not-yet-added.csv",
                ), patch(
                    "database.bootstrap.PUBLIC_MARKET_SIGNALS_PATH",
                    Path(temporary_directory) / "not-yet-added-signals.csv",
                ):
                    initial = ensure_database_ready()
                self.assertEqual(initial["prices_imported"], 6)
                self.assertEqual(initial["market_signals_imported"], 0)

                # После обновления кода новый снимок должен добавиться к
                # существующим данным, не требуя удаления SQLite-файла.
                signals_path = Path(__file__).resolve().parent.parent / "data" / "imports" / "public_market_signals_2026-12-19.csv"
                with patch(
                    "database.bootstrap.ADDITIONAL_PRICES_PATH",
                    additional_path,
                ), patch(
                    "database.bootstrap.PUBLIC_MARKET_SIGNALS_PATH",
                    signals_path,
                ):
                    upgraded = ensure_database_ready()

                self.assertEqual(upgraded["prices_imported"], 38)
                self.assertEqual(upgraded["market_signals_imported"], 12)
                with closing(get_connection()) as connection:
                    total = connection.execute(
                        "SELECT COUNT(*) FROM price_observations"
                    ).fetchone()[0]
                self.assertEqual(total, 284)

    def test_bootstrap_does_not_replace_existing_prices(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope.db"

            with patch("database.db.DB_PATH", temporary_db):
                first = ensure_database_ready()
                self.assertEqual(first["prices_imported"], 44)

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

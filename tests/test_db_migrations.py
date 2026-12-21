"""Проверка миграции старой схемы SQLite."""

import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from database.db import get_connection, initialize_database


class DatabaseMigrationTests(unittest.TestCase):
    def test_connections_wait_for_writes_and_database_uses_wal(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "concurrency.db"

            with patch("database.db.DB_PATH", temporary_db):
                initialize_database()

                with closing(get_connection()) as connection:
                    journal_mode = connection.execute(
                        "PRAGMA journal_mode"
                    ).fetchone()[0]
                    busy_timeout = connection.execute(
                        "PRAGMA busy_timeout"
                    ).fetchone()[0]

                self.assertEqual(str(journal_mode).lower(), "wal")
                self.assertEqual(busy_timeout, 30000)

    def test_existing_tracked_items_receive_hidden_by_default_user_flag(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "legacy-tracked-items.db"

            with patch("database.db.DB_PATH", temporary_db):
                initialize_database()

                with closing(get_connection()) as connection:
                    # Имитируем базу до появления признака ручного импорта.
                    connection.execute(
                        "ALTER TABLE tracked_items DROP COLUMN is_user_added"
                    )
                    connection.execute(
                        "INSERT INTO tracked_items (name, category) VALUES (?, ?)",
                        ("Старая тема вне каталога", "Небольшие игрушки и коллекционные товары"),
                    )
                    connection.commit()

                initialize_database()

                with closing(get_connection()) as connection:
                    columns = {
                        row["name"]
                        for row in connection.execute("PRAGMA table_info(tracked_items)")
                    }
                    row = connection.execute(
                        "SELECT is_user_added FROM tracked_items WHERE name = ?",
                        ("Старая тема вне каталога",),
                    ).fetchone()

                self.assertIn("is_user_added", columns)
                self.assertEqual(row["is_user_added"], 0)


    def test_existing_price_rows_receive_default_rub_currency(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "legacy.db"

            with patch("database.db.DB_PATH", temporary_db):
                initialize_database()

                with closing(get_connection()) as connection:
                    # Имитируем схему предыдущей версии приложения.
                    connection.execute(
                        "ALTER TABLE price_observations DROP COLUMN currency"
                    )
                    tracked_item_id = connection.execute(
                        "INSERT INTO tracked_items (name) VALUES (?)",
                        ("Старая тема",),
                    ).lastrowid
                    source_id = connection.execute(
                        "INSERT INTO sources (name) VALUES (?)",
                        ("Старый источник",),
                    ).lastrowid
                    product_id = connection.execute(
                        """
                        INSERT INTO products (tracked_item_id, name)
                        VALUES (?, ?)
                        """,
                        (tracked_item_id, "Старая модель"),
                    ).lastrowid
                    offer_id = connection.execute(
                        """
                        INSERT INTO offers (product_id, source_id, external_id)
                        VALUES (?, ?, ?)
                        """,
                        (product_id, source_id, "legacy-offer"),
                    ).lastrowid
                    connection.execute(
                        """
                        INSERT INTO price_observations (offer_id, price, observed_at)
                        VALUES (?, ?, ?)
                        """,
                        (offer_id, 1250, "2026-01-10"),
                    )
                    connection.commit()

                initialize_database()

                with closing(get_connection()) as connection:
                    columns = {
                        row["name"]
                        for row in connection.execute(
                            "PRAGMA table_info(price_observations)"
                        )
                    }
                    row = connection.execute(
                        "SELECT price, currency FROM price_observations"
                    ).fetchone()

                self.assertIn("currency", columns)
                self.assertEqual(row["price"], 1250)
                self.assertEqual(row["currency"], "RUB")


if __name__ == "__main__":
    unittest.main()

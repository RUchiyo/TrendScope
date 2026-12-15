import csv
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from collectors.catalog_prices import import_catalog
from database.db import get_connection
from database.seed import seed_database

try:
    from openpyxl import Workbook
except ImportError:  # pragma: no cover - выполняется только без зависимостей
    Workbook = None


HEADERS = [
    "item",
    "name",
    "series",
    "description",
    "seller",
    "variant",
    "price",
    "currency",
    "observed_at",
    "source_name",
    "source_url",
    "brand",
    "official_url",
    "category",
]


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(HEADERS)
        writer.writerows(rows)


def price_row(price, observed_at, seller="Магазин А", variant="Красный"):
    return [
        "Тестовая тема",
        "Тестовая модель",
        "Тестовая серия",
        "Описание тестовой модели",
        seller,
        variant,
        price,
        "RUB",
        observed_at,
        "Тестовая площадка",
        "https://shop.test/offer-1",
        "Тестовый бренд",
        "https://brand.test/official",
        "",
    ]


class CatalogPriceImportTests(unittest.TestCase):
    def test_imports_prices_and_metadata_idempotently(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            temporary_db = temporary_path / "trendscope-test.db"
            csv_path = temporary_path / "prices.csv"

            write_csv(
                csv_path,
                [
                    price_row("2490", "2026-12-01"),
                    price_row("2590", "2026-12-05"),
                    price_row("2490", "2026-12-01"),
                    [
                        "Тестовая тема",
                        "Модель без цены",
                        "Серия без цены",
                        "Сведения без наблюдения цены",
                        "",
                        "",
                        "",
                        "",
                        "",
                        "",
                        "",
                        "",
                        "",
                    ],
                ],
            )

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()
                stats = import_catalog(csv_path)

                self.assertEqual(stats["rows"], 4)
                self.assertEqual(stats["offers_created"], 1)
                self.assertEqual(stats["prices_inserted"], 2)
                self.assertEqual(stats["prices_skipped"], 1)

                with closing(get_connection()) as connection:
                    product = connection.execute(
                        """
                        SELECT
                            p.id, p.brand, p.series, p.description, p.official_url,
                            ti.is_user_added, ti.category
                        FROM products p
                        JOIN tracked_items ti ON ti.id = p.tracked_item_id
                        WHERE ti.name = ? AND p.name = ?
                        """,
                        ("Тестовая тема", "Тестовая модель"),
                    ).fetchone()
                    self.assertEqual(product["brand"], "Тестовый бренд")
                    self.assertEqual(product["official_url"], "https://brand.test/official")
                    self.assertEqual(product["is_user_added"], 1)
                    self.assertEqual(
                        product["category"],
                        "Небольшие игрушки и коллекционные товары",
                    )

                    prices = connection.execute(
                        """
                        SELECT price, currency, observed_at
                        FROM price_observations
                        WHERE offer_id IN (
                            SELECT id FROM offers WHERE product_id = ?
                        )
                        ORDER BY observed_at
                        """,
                        (product["id"],),
                    ).fetchall()
                    self.assertEqual(
                        [(row["price"], row["currency"], row["observed_at"]) for row in prices],
                        [
                            (2490.0, "RUB", "2026-12-01"),
                            (2590.0, "RUB", "2026-12-05"),
                        ],
                    )

                    no_price_product = connection.execute(
                        "SELECT id FROM products WHERE name = ?",
                        ("Модель без цены",),
                    ).fetchone()
                    self.assertIsNotNone(no_price_product)

                repeated = import_catalog(csv_path)
                self.assertEqual(repeated["offers_created"], 0)
                self.assertEqual(repeated["prices_inserted"], 0)
                self.assertEqual(repeated["prices_skipped"], 3)

    def test_import_rejects_mixed_categories_for_same_topic(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            temporary_db = temporary_path / "trendscope-test.db"
            csv_path = temporary_path / "mixed-categories.csv"

            toy_row = price_row("2490", "2026-12-01")
            toy_row[HEADERS.index("category")] = "Небольшие игрушки и коллекционные товары"
            electronics_row = price_row("29.99", "2026-12-02")
            electronics_row[HEADERS.index("category")] = "Компактная электроника"
            write_csv(csv_path, [toy_row, electronics_row])

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()

                with self.assertRaisesRegex(ValueError, "одна тема не может"):
                    import_catalog(csv_path)

                with closing(get_connection()) as connection:
                    offer_count = connection.execute(
                        "SELECT COUNT(*) FROM offers"
                    ).fetchone()[0]
                    price_count = connection.execute(
                        "SELECT COUNT(*) FROM price_observations"
                    ).fetchone()[0]

                self.assertEqual(offer_count, 0)
                self.assertEqual(price_count, 0)

    def test_import_can_assign_compact_electronics_category(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            temporary_db = temporary_path / "trendscope-test.db"
            csv_path = temporary_path / "electronics.csv"

            row = price_row("29.99", "2026-12-01")
            row[HEADERS.index("currency")] = "USD"
            row[HEADERS.index("category")] = "Компактная электроника"
            write_csv(csv_path, [row])

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()
                import_catalog(csv_path)

                with closing(get_connection()) as connection:
                    category = connection.execute(
                        "SELECT category FROM tracked_items WHERE name = ?",
                        ("Тестовая тема",),
                    ).fetchone()["category"]

                self.assertEqual(category, "Компактная электроника")

    def test_rejects_unknown_import_category(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            temporary_db = temporary_path / "trendscope-test.db"
            csv_path = temporary_path / "unknown-category.csv"

            row = price_row("2490", "2026-12-01")
            row[HEADERS.index("category")] = "Бытовая техника"
            write_csv(csv_path, [row])

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()

                with self.assertRaisesRegex(ValueError, "категория"):
                    import_catalog(csv_path)

    def test_conflicting_price_for_same_date_rolls_back_import(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            temporary_db = temporary_path / "trendscope-test.db"
            csv_path = temporary_path / "conflict.csv"

            write_csv(
                csv_path,
                [
                    price_row("2490", "2026-12-01"),
                    price_row("2990", "2026-12-01"),
                ],
            )

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()

                with self.assertRaises(ValueError):
                    import_catalog(csv_path)

                with closing(get_connection()) as connection:
                    offers_count = connection.execute(
                        "SELECT COUNT(*) FROM offers"
                    ).fetchone()[0]
                    prices_count = connection.execute(
                        "SELECT COUNT(*) FROM price_observations"
                    ).fetchone()[0]

                self.assertEqual(offers_count, 0)
                self.assertEqual(prices_count, 0)

    def test_currency_change_for_same_offer_and_date_is_a_conflict(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            temporary_db = temporary_path / "trendscope-test.db"
            csv_path = temporary_path / "currency-conflict.csv"

            rub_row = price_row("2490", "2026-12-01")
            usd_row = price_row("2490", "2026-12-01")
            usd_row[HEADERS.index("currency")] = "USD"
            write_csv(csv_path, [rub_row, usd_row])

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()

                with self.assertRaisesRegex(ValueError, "валюта"):
                    import_catalog(csv_path)

                with closing(get_connection()) as connection:
                    offers_count = connection.execute(
                        "SELECT COUNT(*) FROM offers"
                    ).fetchone()[0]
                    prices_count = connection.execute(
                        "SELECT COUNT(*) FROM price_observations"
                    ).fetchone()[0]

                self.assertEqual(offers_count, 0)
                self.assertEqual(prices_count, 0)

    def test_rejects_non_finite_prices(self):
        for invalid_price in ("nan", "inf", "-inf"):
            with self.subTest(price=invalid_price):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    temporary_path = Path(temporary_directory)
                    temporary_db = temporary_path / "trendscope-test.db"
                    csv_path = temporary_path / "invalid-price.csv"

                    write_csv(csv_path, [price_row(invalid_price, "2026-12-01")])

                    with patch("database.db.DB_PATH", temporary_db):
                        seed_database()

                        with self.assertRaisesRegex(ValueError, "конечным"):
                            import_catalog(csv_path)

    def test_rejects_unsafe_official_product_url(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            temporary_db = temporary_path / "trendscope-test.db"
            csv_path = temporary_path / "unsafe-official-url.csv"

            row = price_row("", "2026-12-01")
            row[HEADERS.index("official_url")] = "javascript:alert(1)"
            write_csv(csv_path, [row])

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()

                with self.assertRaisesRegex(ValueError, "official_url"):
                    import_catalog(csv_path)

    def test_rejects_price_without_required_field(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            temporary_db = temporary_path / "trendscope-test.db"
            csv_path = temporary_path / "invalid.csv"

            row = price_row("2490", "2026-12-01")
            row[HEADERS.index("source_url")] = ""
            write_csv(csv_path, [row])

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()

                with self.assertRaisesRegex(ValueError, "source_url"):
                    import_catalog(csv_path)

    @unittest.skipIf(Workbook is None, "openpyxl не установлен.")
    def test_reads_xlsx_catalog_sheet(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            temporary_db = temporary_path / "trendscope-test.db"
            xlsx_path = temporary_path / "catalog.xlsx"

            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "Каталог"
            sheet.append(HEADERS)
            sheet.append(price_row("1290", "2026-12-10"))
            workbook.save(xlsx_path)

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()
                stats = import_catalog(xlsx_path)

                self.assertEqual(stats["prices_inserted"], 1)


    @unittest.skipIf(Workbook is None, "openpyxl не установлен.")
    def test_shipped_template_rejects_example_rows(self):
        template_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "imports"
            / "catalog_template.xlsx"
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope-test.db"

            with patch("database.db.DB_PATH", temporary_db):
                seed_database()

                with self.assertRaisesRegex(ValueError, "пример"):
                    import_catalog(template_path)

                with closing(get_connection()) as connection:
                    offers_count = connection.execute(
                        "SELECT COUNT(*) FROM offers"
                    ).fetchone()[0]

                self.assertEqual(offers_count, 0)


if __name__ == "__main__":
    unittest.main()

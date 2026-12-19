"""Проверка запуска интерфейса Streamlit на временной базе данных."""

import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from database.bootstrap import ensure_database_ready
from database.db import get_connection

try:
    from streamlit.testing.v1 import AppTest
except ImportError:  # pragma: no cover - выполняется только без зависимостей
    AppTest = None


APP_PATH = Path(__file__).resolve().parent.parent / "main.py"


@unittest.skipIf(AppTest is None, "Streamlit не установлен.")
class StreamlitAppSmokeTests(unittest.TestCase):
    def test_all_pages_render_without_exceptions(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope-app-test.db"

            with patch("database.db.DB_PATH", temporary_db):
                ensure_database_ready()

                # Добавляем ручную тему после базового seed: она не входит
                # в статический список CATALOG_PRODUCTS, но должна быть видна.
                with closing(get_connection()) as connection:
                    item_id = connection.execute(
                        """
                        INSERT INTO tracked_items
                            (name, category, is_user_added)
                        VALUES (?, ?, 1)
                        """,
                        ("Imported compact gadget", "Компактная электроника"),
                    ).lastrowid
                    connection.execute(
                        """
                        INSERT INTO products (tracked_item_id, name, brand, series)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            item_id,
                            "Imported Mini Bluetooth Device",
                            "Test brand",
                            "Mini devices",
                        ),
                    )
                    connection.commit()

                app = AppTest.from_file(str(APP_PATH), default_timeout=60)
                app.run()

                self.assertEqual(list(app.exception), [])
                self.assertEqual(app.radio[0].value, "Каталог")

                app.radio[0].set_value("Каталог").run()
                self.assertEqual(list(app.exception), [], "Каталог")

                search_input = next(
                    widget
                    for widget in app.text_input
                    if widget.label == "Поиск по названию, бренду, серии или описанию"
                )
                search_input.set_value("Imported Mini Bluetooth Device").run()
                self.assertEqual(
                    list(app.exception),
                    [],
                    "Каталог с вручную добавленной моделью",
                )
                self.assertTrue(
                    any(
                        "Imported Mini Bluetooth Device" in element.value
                        for element in app.markdown
                    ),
                    "Ручной товар должен отображаться в каталоге.",
                )

                # Бренд также должен участвовать в поиске.
                search_input.set_value("Test brand").run()
                self.assertEqual(list(app.exception), [], "Поиск по бренду")
                self.assertTrue(
                    any(
                        "Imported Mini Bluetooth Device" in element.value
                        for element in app.markdown
                    ),
                    "Поиск по бренду должен находить модель.",
                )
                search_input.set_value("").run()
                self.assertEqual(list(app.exception), [], "Сброс поиска")

                currency_filter = next(
                    selectbox
                    for selectbox in app.selectbox
                    if selectbox.label == "Валюта цены"
                )
                currency_filter.set_value("USD").run()
                self.assertEqual(list(app.exception), [], "Каталог с фильтром USD")
                self.assertTrue(
                    any(
                        "Найдено моделей: 6" in element.value
                        for element in app.markdown
                    ),
                    "Фильтр USD должен оставлять только шесть моделей с ценами USD.",
                )

                price_sort = next(
                    selectbox
                    for selectbox in app.selectbox
                    if selectbox.label == "Сортировка"
                )
                price_sort.set_value("Сначала ниже цена").run()
                self.assertEqual(list(app.exception), [], "Сортировка цен в USD")

                app.radio[0].set_value("Аналитика").run()
                self.assertEqual(list(app.exception), [], "Аналитика")

                self.assertTrue(
                    any(
                        header.value == "Анализ поискового интереса"
                        for header in app.subheader
                    )
                )


if __name__ == "__main__":
    unittest.main()

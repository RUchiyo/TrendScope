"""Проверка запуска страниц Streamlit на временной базе данных."""

import tempfile
import unittest
from requests import RequestException
from pathlib import Path
from unittest.mock import patch

from database.bootstrap import ensure_database_ready

try:
    from streamlit.testing.v1 import AppTest
except ImportError:  # pragma: no cover - выполняется только без зависимостей
    AppTest = None


APP_PATH = Path(__file__).resolve().parent.parent / "main.py"


@unittest.skipIf(AppTest is None, "Streamlit не установлен.")
class StreamlitAppSmokeTests(unittest.TestCase):
    @patch(
        "product_images.requests.get",
        side_effect=RequestException("network disabled in smoke test"),
    )
    def test_all_pages_render_without_exceptions(self, _mock_get):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope-app-test.db"

            with patch("database.db.DB_PATH", temporary_db):
                ensure_database_ready()

                app = AppTest.from_file(str(APP_PATH), default_timeout=60)
                app.run()

                self.assertEqual(list(app.exception), [])
                self.assertEqual(app.radio[0].value, "Обзор")
                self.assertTrue(any(header.value == "Популярные товары и рыночные тренды" for header in app.subheader))
                self.assertEqual(
                    sum(button.label == "Открыть товар →" for button in app.button),
                    10,
                    "На главной странице должны отображаться десять товарных карточек",
                )
                self.assertFalse(
                    any("Barbie" in markdown.value for markdown in app.markdown),
                    "Barbie не должна отображаться на главной странице",
                )

                popular_button = next(
                    button for button in app.button
                    if button.label == "Открыть товар →"
                )
                popular_button.click().run()
                navigation_radio = next(
                    widget for widget in app.radio if widget.label == "Разделы"
                )
                self.assertEqual(navigation_radio.value, "Каталог")
                self.assertTrue(any(header.value == "Карточка товара" for header in app.subheader))
                self.assertTrue(
                    any(widget.value == "Сначала популярные" for widget in app.selectbox),
                    "Каталог должен открываться с приоритетом популярных товаров",
                )
                self.assertEqual(list(app.exception), [], "Открытие товара")

                navigation_radio = next(
                    widget for widget in app.radio if widget.label == "Разделы"
                )
                navigation_radio.set_value("Обзор").run()

                navigation_radio = next(
                    widget for widget in app.radio if widget.label == "Разделы"
                )
                navigation_radio.set_value("Обзор").run()
                self.assertEqual(list(app.exception), [], "Обзор")

                navigation_radio = next(
                    widget for widget in app.radio if widget.label == "Разделы"
                )
                navigation_radio.set_value("Аналитика").run()
                self.assertEqual(list(app.exception), [], "Аналитика")
                self.assertTrue(
                    any(
                        header.value == "Популярность и рыночные индикаторы"
                        for header in app.subheader
                    )
                )


if __name__ == "__main__":
    unittest.main()

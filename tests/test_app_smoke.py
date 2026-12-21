"""Smoke test for the single-page search and selected-product graph."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.bootstrap import ensure_database_ready

try:
    from streamlit.testing.v1 import AppTest
except ImportError:  # pragma: no cover - used only without Streamlit
    AppTest = None


APP_PATH = Path(__file__).resolve().parent.parent / "main.py"


@unittest.skipIf(AppTest is None, "Streamlit is not installed.")
class StreamlitAppSmokeTests(unittest.TestCase):
    def test_search_and_product_card_render_without_exceptions(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope-app-test.db"

            with patch("database.db.DB_PATH", temporary_db):
                ensure_database_ready()

                app = AppTest.from_file(str(APP_PATH), default_timeout=60)
                app.run()

                self.assertEqual(list(app.exception), [])
                self.assertTrue(
                    any(
                        text_input.label == "Поиск по названию, бренду, серии или описанию"
                        for text_input in app.text_input
                    ),
                    "Приложение должно сразу открываться на поиске товаров",
                )
                self.assertTrue(
                    any(header.value == "Поиск товаров" for header in app.title),
                    "В интерфейсе должна быть одна основная страница поиска",
                )
                self.assertFalse(
                    any("Аналитика" in markdown.value for markdown in app.markdown),
                    "Отдельный раздел аналитики не должен отображаться",
                )
                product_buttons = [
                    button for button in app.button
                    if button.label == "Открыть карточку →"
                ]
                self.assertEqual(len(product_buttons), 10)

                product_buttons[0].click().run()
                self.assertEqual(list(app.exception), [], "Открытие карточки товара")
                self.assertTrue(
                    any(header.value == "Карточка товара" for header in app.subheader)
                )
                self.assertTrue(
                    any(radio.label == "Показатель" for radio in app.radio),
                    "В карточке товара должен быть один переключатель графика",
                )
                self.assertFalse(
                    any("Barbie" in markdown.value for markdown in app.markdown),
                    "Barbie не должна появляться отдельной строкой",
                )
                self.assertEqual(list(app.exception), [])


if __name__ == "__main__":
    unittest.main()

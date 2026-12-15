"""Проверка запуска интерфейса Streamlit на временной базе данных."""

import tempfile
import unittest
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
    def test_all_pages_render_without_exceptions(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_db = Path(temporary_directory) / "trendscope-app-test.db"

            with patch("database.db.DB_PATH", temporary_db):
                ensure_database_ready()

                app = AppTest.from_file(str(APP_PATH), default_timeout=60)
                app.run()

                self.assertEqual(list(app.exception), [])
                self.assertEqual(app.radio[0].value, "Обзор")

                app.radio[0].set_value("Каталог").run()
                self.assertEqual(list(app.exception), [], "Каталог")

                currency_filter = next(
                    selectbox
                    for selectbox in app.selectbox
                    if selectbox.label == "Валюта цены"
                )
                currency_filter.set_value("USD").run()
                self.assertEqual(list(app.exception), [], "Каталог с фильтром USD")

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

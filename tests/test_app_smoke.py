"""Проверка запуска интерфейса Streamlit на временной базе данных."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.seed import seed_database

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
                seed_database()

                app = AppTest.from_file(str(APP_PATH), default_timeout=60)
                app.run()

                self.assertEqual(list(app.exception), [])
                self.assertEqual(app.radio[0].value, "Обзор")

                for page in ("Каталог", "Аналитика"):
                    app.radio[0].set_value(page).run()
                    self.assertEqual(list(app.exception), [], page)

                self.assertTrue(
                    any(
                        header.value == "Анализ поискового интереса"
                        for header in app.subheader
                    )
                )


if __name__ == "__main__":
    unittest.main()

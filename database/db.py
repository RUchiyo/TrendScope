import sqlite3
from pathlib import Path


# Корневая папка проекта
BASE_DIR = Path(__file__).resolve().parent.parent

# Путь к файлу базы данных
DB_PATH = BASE_DIR / "data" / "trendscope.db"


def get_connection():
    """Создаёт подключение к базе данных."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Не падаем сразу при короткой записи из другого сеанса Streamlit.
    connection = sqlite3.connect(DB_PATH, timeout=30.0)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA busy_timeout = 30000")

    # Включаем проверку внешних ключей.
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Создаёт таблицы базы данных, если их ещё нет."""

    connection = get_connection()

    try:
        # WAL позволяет параллельно читать базу во время коротких записей.
        # busy_timeout выше даёт SQLite время дождаться завершения записи.
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute("PRAGMA synchronous = NORMAL")
        connection.executescript("""

            CREATE TABLE IF NOT EXISTS tracked_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                category TEXT,
                is_user_added INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tracked_item_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                brand TEXT,
                series TEXT,
                description TEXT,
                official_url TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (tracked_item_id)
                    REFERENCES tracked_items(id)
                    ON DELETE CASCADE,

                UNIQUE (tracked_item_id, name)
            );

            CREATE TABLE IF NOT EXISTS sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                url TEXT,
                description TEXT
            );

            CREATE TABLE IF NOT EXISTS offers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                source_id INTEGER NOT NULL,
                external_id TEXT,
                seller TEXT,
                variant TEXT,
                url TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (product_id)
                    REFERENCES products(id),

                FOREIGN KEY (source_id)
                    REFERENCES sources(id),

                UNIQUE (source_id, external_id)
            );

            CREATE TABLE IF NOT EXISTS popularity_observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tracked_item_id INTEGER,
                product_id INTEGER,
                source_id INTEGER NOT NULL,
                metric TEXT NOT NULL,
                value REAL NOT NULL,
                unit TEXT,
                observed_at TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (tracked_item_id)
                    REFERENCES tracked_items(id),

                FOREIGN KEY (product_id)
                    REFERENCES products(id),

                FOREIGN KEY (source_id)
                    REFERENCES sources(id),

                CHECK (
                    (tracked_item_id IS NOT NULL AND product_id IS NULL)
                    OR
                    (tracked_item_id IS NULL AND product_id IS NOT NULL)
                )
            );

            CREATE TABLE IF NOT EXISTS price_observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                offer_id INTEGER NOT NULL,
                price REAL NOT NULL CHECK (price >= 0),
                currency TEXT NOT NULL DEFAULT 'RUB',
                observed_at TEXT NOT NULL,

                FOREIGN KEY (offer_id)
                    REFERENCES offers(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS collection_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id INTEGER NOT NULL,
                started_at TEXT NOT NULL,
                finished_at TEXT,
                status TEXT NOT NULL,
                records_collected INTEGER NOT NULL DEFAULT 0,
                error_message TEXT,

                FOREIGN KEY (source_id)
                    REFERENCES sources(id)
            );

            CREATE TABLE IF NOT EXISTS product_demo_observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                metric TEXT NOT NULL,
                value REAL NOT NULL CHECK (value >= 0),
                unit TEXT NOT NULL,
                currency TEXT,
                observed_at TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id)
                    REFERENCES products(id)
                    ON DELETE CASCADE,
                UNIQUE (product_id, metric, observed_at)
            );

            CREATE INDEX IF NOT EXISTS idx_demo_observations_product_metric
                ON product_demo_observations(product_id, metric, observed_at);

            CREATE INDEX IF NOT EXISTS idx_products_tracked_item
                ON products(tracked_item_id);

            CREATE INDEX IF NOT EXISTS idx_popularity_tracked_item
                ON popularity_observations(tracked_item_id, observed_at);

            CREATE INDEX IF NOT EXISTS idx_popularity_product
                ON popularity_observations(product_id, observed_at);

            CREATE INDEX IF NOT EXISTS idx_price_offer
                ON price_observations(offer_id, observed_at);

            CREATE INDEX IF NOT EXISTS idx_offers_product
                ON offers(product_id);

        """)

        # Мягкая миграция для баз, созданных до появления сведений
        # о бренде и официальной странице товара.
        product_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(products)")
        }
        if "brand" not in product_columns:
            connection.execute("ALTER TABLE products ADD COLUMN brand TEXT")
        if "official_url" not in product_columns:
            connection.execute("ALTER TABLE products ADD COLUMN official_url TEXT")

        # Мягкая миграция для старых баз: темы из ручного импорта
        # помечаются отдельно, чтобы включать их в каталог, не показывая
        # случайные устаревшие строки прошлых версий.
        tracked_item_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(tracked_items)")
        }
        if "is_user_added" not in tracked_item_columns:
            connection.execute(
                "ALTER TABLE tracked_items "
                "ADD COLUMN is_user_added INTEGER NOT NULL DEFAULT 0"
            )

        # Миграция старых баз, в которых цены ещё не хранили валюту.
        price_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(price_observations)")
        }
        if "currency" not in price_columns:
            connection.execute(
                "ALTER TABLE price_observations "
                "ADD COLUMN currency TEXT NOT NULL DEFAULT 'RUB'"
            )

        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("База данных TrendScope успешно создана!")
    print(f"Расположение: {DB_PATH}")

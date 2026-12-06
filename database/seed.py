from database.db import initialize_database, get_connection


DEMO_SOURCE = "Демонстрационный набор"

DEMO_PRODUCTS = [
    {
        "item": "Labubu",
        "name": "Labubu Exciting Macaron",
        "series": "The Monsters",
        "description": "Коллекционная фигурка серии Exciting Macaron",
        "offers": [
            {
                "id": "demo-labubu-macaron-1",
                "seller": "Демонстрационный продавец 1",
                "variant": "Lychee Berry",
                "prices": [2390, 2450, 2490],
            },
            {
                "id": "demo-labubu-macaron-2",
                "seller": "Демонстрационный продавец 2",
                "variant": "Lychee Berry",
                "prices": [2590, 2590, 2690],
            },
        ],
    },
    {
        "item": "Labubu",
        "name": "Labubu Have a Seat",
        "series": "The Monsters",
        "description": "Коллекционная фигурка серии Have a Seat",
        "offers": [
            {
                "id": "demo-labubu-seat-1",
                "seller": "Демонстрационный продавец 1",
                "variant": "Sisi",
                "prices": [2890, 2950, 2990],
            },
            {
                "id": "demo-labubu-seat-2",
                "seller": "Демонстрационный продавец 3",
                "variant": "Dada",
                "prices": [3090, 3090, 3150],
            },
        ],
    },
    {
        "item": "Pop It",
        "name": "Pop It Classic",
        "series": "Classic",
        "description": "Классическая антистресс-игрушка",
        "offers": [
            {
                "id": "demo-popit-1",
                "seller": "Демонстрационный продавец 2",
                "variant": "Purple",
                "prices": [390, 420, 450],
            },
            {
                "id": "demo-popit-2",
                "seller": "Демонстрационный продавец 3",
                "variant": "Blue",
                "prices": [490, 490, 520],
            },
        ],
    },
    {
        "item": "Spinner",
        "name": "Spinner Classic",
        "series": "Classic",
        "description": "Классическая вращающаяся игрушка",
        "offers": [
            {
                "id": "demo-spinner-1",
                "seller": "Демонстрационный продавец 1",
                "variant": "Black",
                "prices": [350, 370, 390],
            },
            {
                "id": "demo-spinner-2",
                "seller": "Демонстрационный продавец 2",
                "variant": "Rainbow",
                "prices": [420, 420, 430],
            },
        ],
    },
]

OBSERVATION_DATES = [
    "2026-12-04",
    "2026-12-05",
    "2026-12-06",
]


def seed_database():
    initialize_database()

    connection = get_connection()

    try:
        with connection:
            connection.execute(
                """
                INSERT OR IGNORE INTO sources (name, description)
                VALUES (?, ?)
                """,
                (
                    DEMO_SOURCE,
                    "Искусственные данные для проверки приложения. "
                    "Не являются реальными рыночными наблюдениями.",
                ),
            )

            source_id = connection.execute(
                "SELECT id FROM sources WHERE name = ?",
                (DEMO_SOURCE,),
            ).fetchone()["id"]

            for product_data in DEMO_PRODUCTS:
                item_name = product_data["item"]

                connection.execute(
                    """
                    INSERT OR IGNORE INTO tracked_items
                        (name, description, category)
                    VALUES (?, ?, ?)
                    """,
                    (
                        item_name,
                        f"Товарная категория: {item_name}",
                        "Коллекционные фигурки и игрушки",
                    ),
                )

                item_id = connection.execute(
                    "SELECT id FROM tracked_items WHERE name = ?",
                    (item_name,),
                ).fetchone()["id"]

                connection.execute(
                    """
                    INSERT OR IGNORE INTO products
                        (tracked_item_id, name, series, description)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        item_id,
                        product_data["name"],
                        product_data["series"],
                        product_data["description"],
                    ),
                )

                product_id = connection.execute(
                    """
                    SELECT id FROM products
                    WHERE tracked_item_id = ? AND name = ?
                    """,
                    (item_id, product_data["name"]),
                ).fetchone()["id"]

                for offer_data in product_data["offers"]:
                    connection.execute(
                        """
                        INSERT OR IGNORE INTO offers
                            (product_id, source_id, external_id,
                             seller, variant)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            product_id,
                            source_id,
                            offer_data["id"],
                            offer_data["seller"],
                            offer_data["variant"],
                        ),
                    )

                    offer_id = connection.execute(
                        """
                        SELECT id FROM offers
                        WHERE source_id = ? AND external_id = ?
                        """,
                        (source_id, offer_data["id"]),
                    ).fetchone()["id"]

                    for observed_at, price in zip(
                        OBSERVATION_DATES,
                        offer_data["prices"],
                    ):
                        exists = connection.execute(
                            """
                            SELECT 1 FROM price_observations
                            WHERE offer_id = ? AND observed_at = ?
                            """,
                            (offer_id, observed_at),
                        ).fetchone()

                        if exists is None:
                            connection.execute(
                                """
                                INSERT INTO price_observations
                                    (offer_id, price, observed_at)
                                VALUES (?, ?, ?)
                                """,
                                (offer_id, price, observed_at),
                            )

    finally:
        connection.close()

    print("Демонстрационные данные успешно добавлены.")
    print("Они не являются реальными рыночными наблюдениями.")


if __name__ == "__main__":
    seed_database()

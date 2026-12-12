"""Заполнение базы демонстрационным каталогом и учебными временными рядами.

Все цены и иллюстративные ряды, создаваемые этим модулем, являются
синтетическими демонстрационными данными и не описывают реальный рынок.
"""

from datetime import date, timedelta
from math import cos, exp, pi, sin

from database.db import initialize_database, get_connection


DEMO_SOURCE = "Демонстрационный набор предложений и цен"
DEMO_TREND_SOURCE = "Демо-графики поискового интереса — условные модели"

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

EXTRA_DEMO_PRODUCTS = [
    ("Sonny Angel", "sonny-angel", "Sonny Angel Animal Series", "Animal Series", "Миниатюрная коллекционная фигурка ангела из тематической серии.", 1290, "Rabbit", "Duck"),
    ("Smiski", "smiski", "Smiski Living Series", "Living Series", "Светящаяся в темноте миниатюрная фигурка-персонаж.", 1490, "Reading", "Stretching"),
    ("Sylvanian Families", "sylvanian", "Sylvanian Families Starter Set", "Families", "Коллекционный набор миниатюрных фигурок лесных животных.", 2490, "Rabbit family", "Squirrel family"),
    ("Jellycat", "jellycat", "Jellycat Bashful Bunny", "Bashful", "Мягкая плюшевая игрушка в коллекционном формате.", 3490, "Cream", "Blush"),
    ("Hot Wheels", "hot-wheels", "Hot Wheels Premium Car", "Premium", "Коллекционная масштабная модель спортивного автомобиля.", 790, "Blue edition", "Red edition"),
    ("Matchbox", "matchbox", "Matchbox Moving Parts", "Moving Parts", "Металлическая модель автомобиля с подвижными элементами.", 690, "City vehicle", "Classic vehicle"),
    ("Beyblade X", "beyblade-x", "Beyblade X Starter", "Starter Series", "Игровой волчок для настольных баталий.", 1390, "Attack type", "Defense type"),
    ("Коллекционные роботы", "robots", "Mecha Robot Figure", "Mecha Series", "Демонстрационная модель коллекционного робота.", 2190, "Silver", "Blue"),
    ("Фэнтезийные драконы", "dragons", "Fantasy Dragon Figure", "Dragon Series", "Декоративная миниатюрная фигурка фантастического дракона.", 1790, "Fire dragon", "Ice dragon"),
    ("Пиратские миниатюры", "pirates", "Pirate Captain Figure", "Pirate Series", "Коллекционная фигурка персонажа пиратской тематики.", 1190, "Captain", "Sailor"),
    ("Коллекционные кошки", "cats", "Mini Cat Figure Set", "Cats Collection", "Набор небольших декоративных фигурок кошек.", 990, "Orange cat", "Gray cat"),
    ("Коллекционные собаки", "dogs", "Mini Dog Figure Set", "Dogs Collection", "Набор небольших декоративных фигурок собак.", 990, "Corgi", "Shiba"),
    ("Коллекционные мишки", "teddy", "Classic Teddy Figure", "Bear Collection", "Коллекционная миниатюра плюшевого медведя.", 1590, "Honey", "Mocha"),
    ("Фигурки blind box", "blind-box", "Mystery Blind Box Figure", "Mystery Series", "Фигурка-сюрприз в закрытой коллекционной упаковке.", 1090, "Series A", "Series B"),
    ("Фигурки супергероев", "superheroes", "Superhero Action Figure", "Hero Collection", "Демонстрационная фигурка героя с подвижными элементами.", 1690, "Red suit", "Blue suit"),
    ("Gundam", "gundam", "Gundam High Grade Model", "High Grade", "Пластиковая сборная модель робота для коллекционирования.", 2790, "Mobile suit A", "Mobile suit B"),
    ("Динозавры", "dinosaurs", "Dinosaur Figure Set", "Prehistoric Series", "Коллекционные фигурки динозавров.", 1290, "T-Rex", "Triceratops"),
    ("Инопланетные фигурки", "aliens", "Space Alien Figure", "Space Series", "Фантазийная миниатюра инопланетного персонажа.", 1490, "Green alien", "Blue alien"),
    ("Фигурки-грибочки", "mushrooms", "Forest Mushroom Figure", "Forest Series", "Небольшая декоративная фигурка персонажа-грибочка.", 990, "Red cap", "Blue cap"),
    ("Игрушки-акулы", "sharks", "Ocean Shark Figure", "Ocean Series", "Миниатюрная фигурка морского животного.", 890, "Great white", "Hammerhead"),
    ("Модели поездов", "trains", "Miniature Railway Train", "Railway Series", "Коллекционная модель железнодорожного локомотива.", 3290, "Passenger", "Freight"),
    ("Игрушечные скутеры", "scooters", "Mini Ride Scooter", "Mini Ride", "Миниатюрная модель городского скутера.", 1090, "Mint", "Coral"),
    ("Конструкторы", "building-blocks", "Creative Building Blocks Set", "Creator Series", "Демонстрационный набор деталей для сборки моделей.", 1890, "Starter set", "Advanced set"),
    ("Кукольные домики", "dollhouses", "Mini Home Dollhouse", "Mini Home", "Миниатюрный игровой набор с интерьером дома.", 3190, "Pastel house", "Wood house"),
    ("Squishy-пельмени", "squishy-dumplings", "Squishy Dumpling Set", "Food Series", "Мягкие антистресс-игрушки в форме миниатюрных пельменей.", 590, "Classic set", "Color set"),
    ("Гоночные машинки", "racing-cars", "Racing Die-Cast Car", "Racing Series", "Коллекционная масштабная модель гоночного автомобиля.", 890, "Track edition", "Street edition"),
]

EXTRA_TREND_ITEM = "Коллекционные миниатюры"

OBSERVATION_DATES = [
    "2026-12-04",
    "2026-12-05",
    "2026-12-06",
]

TREND_METRIC = "illustrative_interest_index"
TREND_UNIT = "synthetic_relative_index_0_100"
TREND_START = date(2021, 12, 5)
TREND_WEEKS = 262

# Форма кривой, пик/середина, амплитуда и базовый уровень.
# Это только демонстрационные параметры, а не реальные замеры.
TREND_PROFILES = {
    "Labubu": ("viral", 182, 91, 3),
    "Pop It": ("declining", 28, 62, 3),
    "Spinner": ("seasonal", 130, 17, 7),
    "Sonny Angel": ("growth", 165, 59, 4),
    "Smiski": ("growth", 195, 43, 4),
    "Sylvanian Families": ("stable", 100, 12, 18),
    "Jellycat": ("growth", 205, 51, 5),
    "Hot Wheels": ("seasonal", 115, 18, 30),
    "Matchbox": ("stable", 100, 11, 16),
    "Beyblade X": ("viral", 231, 66, 3),
    "Коллекционные роботы": ("emerging", 228, 70, 2),
    "Фэнтезийные драконы": ("cyclic", 95, 22, 12),
    "Пиратские миниатюры": ("declining", 75, 22, 5),
    "Коллекционные кошки": ("seasonal", 145, 22, 18),
    "Коллекционные собаки": ("stable", 110, 13, 17),
    "Коллекционные мишки": ("stable", 130, 9, 15),
    "Фигурки blind box": ("viral", 215, 58, 4),
    "Фигурки супергероев": ("cyclic", 170, 23, 16),
    "Gundam": ("stable", 155, 16, 20),
    "Динозавры": ("seasonal", 92, 24, 16),
    "Инопланетные фигурки": ("emerging", 235, 54, 2),
    "Фигурки-грибочки": ("cyclic", 125, 28, 8),
    "Игрушки-акулы": ("seasonal", 180, 19, 13),
    "Модели поездов": ("stable", 90, 10, 14),
    "Игрушечные скутеры": ("viral", 165, 42, 4),
    "Конструкторы": ("stable", 135, 14, 22),
    "Кукольные домики": ("growth", 185, 35, 7),
    "Squishy-пельмени": ("viral", 246, 74, 2),
    "Гоночные машинки": ("cyclic", 150, 21, 17),
    "Коллекционные миниатюры": ("growth", 125, 27, 8),
}


def _safe_slug(text):
    return (
        text.lower()
        .replace(" ", "-")
        .replace("ё", "e")
        .replace("—", "-")
    )


def _synthetic_interest_value(week, profile, center, amplitude, baseline, phase):
    """Формирует условную кривую для демонстрации интерфейса."""
    if profile == "viral":
        curve = baseline + amplitude * exp(-((week - center) / 23) ** 2)
    elif profile == "growth":
        curve = baseline + amplitude / (1 + exp(max(-60, min(60, -(week - center) / 30))))
    elif profile == "declining":
        curve = baseline + amplitude * exp(-week / max(35, center + 40))
    elif profile == "seasonal":
        curve = baseline + amplitude * (0.5 + 0.5 * sin(2 * pi * week / 52 + phase))
    elif profile == "cyclic":
        curve = baseline + amplitude * (0.5 + 0.5 * sin(2 * pi * week / 72 + phase))
    elif profile == "emerging":
        curve = baseline + amplitude / (1 + exp(max(-60, min(60, -(week - center) / 9))))
    else:
        curve = baseline + amplitude * 0.48 + amplitude * 0.12 * sin(
            2 * pi * week / 84 + phase
        )

    noise = 2.2 * sin(week * 1.71 + phase) + 1.1 * cos(week * 0.39 + phase * 1.7)
    return round(max(0, min(100, curve + noise)), 1)


def _ensure_tracked_item(connection, item_name):
    connection.execute(
        """
        INSERT OR IGNORE INTO tracked_items
            (name, description, category)
        VALUES (?, ?, ?)
        """,
        (
            item_name,
            f"Демонстрационная товарная тема: {item_name}",
            "Коллекционные фигурки и игрушки",
        ),
    )
    row = connection.execute(
        "SELECT id FROM tracked_items WHERE name = ?",
        (item_name,),
    ).fetchone()
    return row["id"]


def _add_product(connection, source_id, product_data):
    item_id = _ensure_tracked_item(connection, product_data["item"])

    connection.execute(
        """
        INSERT OR IGNORE INTO products
            (tracked_item_id, name, series, description)
        VALUES (?, ?, ?, ?)
        """,
        (
            item_id,
            product_data["name"],
            product_data.get("series"),
            product_data.get("description"),
        ),
    )

    product_id = connection.execute(
        """
        SELECT id FROM products
        WHERE tracked_item_id = ? AND name = ?
        """,
        (item_id, product_data["name"]),
    ).fetchone()["id"]

    offers = product_data.get("offers")
    if offers is None:
        base = product_data["base_price"]
        variant_a = product_data["variant_a"]
        variant_b = product_data["variant_b"]
        slug = product_data["slug"]

        offers = [
            {
                "id": f"demo-extra-{slug}-1",
                "seller": "Демонстрационный продавец A",
                "variant": variant_a,
                "prices": [
                    round(base * 0.96),
                    round(base * 0.98),
                    base,
                ],
            },
            {
                "id": f"demo-extra-{slug}-2",
                "seller": "Демонстрационный продавец B",
                "variant": variant_b,
                "prices": [
                    round(base * 1.06),
                    round(base * 1.03),
                    round(base * 1.04),
                ],
            },
        ]

    for offer_data in offers:
        connection.execute(
            """
            INSERT OR IGNORE INTO offers
                (product_id, source_id, external_id, seller, variant)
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

        for observed_at, price in zip(OBSERVATION_DATES, offer_data["prices"]):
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
                    INSERT INTO price_observations (offer_id, price, observed_at)
                    VALUES (?, ?, ?)
                    """,
                    (offer_id, price, observed_at),
                )


def _seed_illustrative_interest(connection):
    connection.execute(
        """
        INSERT OR IGNORE INTO sources (name, url, description)
        VALUES (?, ?, ?)
        """,
        (
            DEMO_TREND_SOURCE,
            None,
            "Синтетические временные ряды для демонстрации графиков TrendScope. "
            "Это не данные Google Trends и не реальные замеры популярности.",
        ),
    )

    source_id = connection.execute(
        "SELECT id FROM sources WHERE name = ?",
        (DEMO_TREND_SOURCE,),
    ).fetchone()["id"]

    item_names = [
        product["item"] for product in DEMO_PRODUCTS
    ] + [
        product[0] for product in EXTRA_DEMO_PRODUCTS
    ] + [EXTRA_TREND_ITEM]

    for item_index, item_name in enumerate(item_names):
        tracked_item_id = _ensure_tracked_item(connection, item_name)
        profile, center, amplitude, baseline = TREND_PROFILES[item_name]
        phase = item_index * 0.63

        for week in range(TREND_WEEKS):
            observed_at = (TREND_START + timedelta(days=7 * week)).isoformat()

            exists = connection.execute(
                """
                SELECT 1
                FROM popularity_observations
                WHERE tracked_item_id = ?
                    AND product_id IS NULL
                    AND source_id = ?
                    AND metric = ?
                    AND unit = ?
                    AND observed_at = ?
                """,
                (
                    tracked_item_id,
                    source_id,
                    TREND_METRIC,
                    TREND_UNIT,
                    observed_at,
                ),
            ).fetchone()

            if exists is not None:
                continue

            value = _synthetic_interest_value(
                week,
                profile,
                center,
                amplitude,
                baseline,
                phase,
            )

            connection.execute(
                """
                INSERT INTO popularity_observations (
                    tracked_item_id, product_id, source_id,
                    metric, value, unit, observed_at
                )
                VALUES (?, NULL, ?, ?, ?, ?, ?)
                """,
                (
                    tracked_item_id,
                    source_id,
                    TREND_METRIC,
                    value,
                    TREND_UNIT,
                    observed_at,
                ),
            )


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
                    "Синтетические демонстрационные предложения и цены. "
                    "Не являются реальными рыночными наблюдениями.",
                ),
            )

            source_id = connection.execute(
                "SELECT id FROM sources WHERE name = ?",
                (DEMO_SOURCE,),
            ).fetchone()["id"]

            for product_data in DEMO_PRODUCTS:
                _add_product(connection, source_id, product_data)

            for (
                item, slug, name, series, description,
                base_price, variant_a, variant_b
            ) in EXTRA_DEMO_PRODUCTS:
                _add_product(
                    connection,
                    source_id,
                    {
                        "item": item,
                        "slug": slug,
                        "name": name,
                        "series": series,
                        "description": description,
                        "base_price": base_price,
                        "variant_a": variant_a,
                        "variant_b": variant_b,
                    },
                )

            _seed_illustrative_interest(connection)

    finally:
        connection.close()

    print("Демонстрационный каталог и временные ряды успешно добавлены.")
    print("Цены и дополнительные графики являются синтетическими.")
    print("Реальные наблюдения Google Trends хранятся отдельно.")


if __name__ == "__main__":
    seed_database()

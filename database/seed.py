"""Заполнение базы реальным каталогом и учебными временными рядами.

Каталог собран вручную по официальным страницам брендов и открытым
энциклопедическим источникам. Цены и предложения продавцов в этот модуль
намеренно не добавлены: их нужно фиксировать отдельно, с датой, валютой и
ссылкой на конкретную площадку.

Временные ряды поискового интереса, создаваемые этим модулем, являются
синтетическими демонстрационными данными и не описывают реальный рынок.
"""

from datetime import date, timedelta
from math import cos, exp, pi, sin

from database.db import initialize_database, get_connection


DEMO_TREND_SOURCE = "Демо-графики поискового интереса — условные модели"
LEGACY_DEMO_SOURCE = "Демонстрационный набор"

# 30 товарных тем каталога. Для каждой темы указана одна реальная модель
# или реальная продуктовая линейка, её бренд, серия, краткое описание и
# официальная страница (либо открытая энциклопедическая статья, если у
# линейки нет отдельной официальной страницы).
CATALOG_PRODUCTS = [
    {
        "item": "Labubu",
        "brand": "Pop Mart",
        "name": "LABUBU The Monsters Plush Pendant",
        "series": "The Monsters",
        "description": (
            "Коллекционный плюшевый брелок-подвеска с персонажем Labubu "
            "из серии The Monsters."
        ),
        "official_url": "https://www.popmart.com/us/collection/143/labubu-plush",
    },
    {
        "item": "Pop It",
        "brand": "Buffalo Games",
        "name": "Pop It! Fidget Toy",
        "series": "Pop It!",
        "description": (
            "Антистресс-игрушка с пузырьками, которые можно вдавливать "
            "и выгибать обратно."
        ),
        "official_url": "https://buffalogames.com/",
    },
    {
        "item": "Spinner",
        "brand": "Разные производители",
        "name": "Fidget Spinner",
        "series": "Fidget toy",
        "description": (
            "Вращающаяся антистресс-игрушка с центральным подшипником "
            "и утяжелёнными лопастями."
        ),
        "official_url": "https://en.wikipedia.org/wiki/Fidget_spinner",
    },
    {
        "item": "Sonny Angel",
        "brand": "Dreams Inc.",
        "name": "Sonny Angel Animal Series",
        "series": "Animal Series",
        "description": (
            "Миниатюрная фигурка ангела в закрытой коробке; в серии "
            "представлены персонажи в образах животных."
        ),
        "official_url": "https://www.sonnyangel.com/en/products/",
    },
    {
        "item": "Smiski",
        "brand": "Dreams Inc.",
        "name": "Smiski Living Series",
        "series": "Living Series",
        "description": (
            "Светящаяся в темноте фигурка в закрытой коробке, изображающая "
            "повседневные занятия."
        ),
        "official_url": "https://smiski.com/e/products/living/",
    },
    {
        "item": "Sylvanian Families",
        "brand": "Epoch",
        "name": "Sylvanian Families House",
        "series": "Sylvanian Families",
        "description": (
            "Набор с домиком и фигурками животных для коллекционной "
            "сюжетной игры."
        ),
        "official_url": "https://www.sylvanianfamilies.com/en-uk/",
    },
    {
        "item": "Jellycat",
        "brand": "Jellycat",
        "name": "Bashful Bunny",
        "series": "Bashful",
        "description": (
            "Мягкая плюшевая игрушка-зайка из коллекции Bashful; "
            "выпускается в разных размерах и цветах."
        ),
        "official_url": "https://jellycat.com/collections/bashful-bunnies/",
    },
    {
        "item": "Hot Wheels",
        "brand": "Mattel",
        "name": "Hot Wheels Premium Car Culture",
        "series": "Premium",
        "description": (
            "Коллекционная модель автомобиля масштаба 1:64 с металлическим "
            "кузовом и детализированным декором."
        ),
        "official_url": "https://shop.mattel.com/collections/hot-wheels-premium",
    },
    {
        "item": "Matchbox",
        "brand": "Mattel",
        "name": "Matchbox Moving Parts",
        "series": "Moving Parts",
        "description": (
            "Металлическая модель автомобиля масштаба 1:64 с открывающимися "
            "или подвижными элементами."
        ),
        "official_url": "https://shop.mattel.com/collections/matchbox",
    },
    {
        "item": "Beyblade X",
        "brand": "Takara Tomy / Hasbro",
        "name": "Beyblade X Starter Pack",
        "series": "Beyblade X",
        "description": (
            "Набор для запуска и сражения волчков Beyblade X; включает "
            "волчок и пусковое устройство."
        ),
        "official_url": "https://beyblade.com/",
    },
    {
        "item": "Коллекционные роботы",
        "brand": "Hasbro",
        "name": "Transformers Generations",
        "series": "Generations",
        "description": (
            "Коллекционная фигурка трансформера с трансформацией между "
            "роботом и альтернативной формой."
        ),
        "official_url": "https://www.hasbropulse.com/collections/transformers",
    },
    {
        "item": "Фэнтезийные драконы",
        "brand": "Schleich",
        "name": "Schleich Eldrador Creatures Dragon",
        "series": "Eldrador Creatures",
        "description": (
            "Раскрашенная вручную фигурка дракона из фэнтезийной серии "
            "Eldrador Creatures."
        ),
        "official_url": "https://us.schleich-s.com/collections/eldrador",
    },
    {
        "item": "Пиратские миниатюры",
        "brand": "Playmobil",
        "name": "Playmobil Pirates",
        "series": "Pirates",
        "description": (
            "Набор фигурок и аксессуаров пиратской тематики для сюжетной "
            "игры."
        ),
        "official_url": "https://www.playmobil.com/en-us/web-shop/pirates/",
    },
    {
        "item": "Коллекционные кошки",
        "brand": "Schleich",
        "name": "Schleich Farm World Cat",
        "series": "Farm World",
        "description": (
            "Раскрашенная вручную фигурка кошки из серии Farm World."
        ),
        "official_url": "https://us.schleich-s.com/collections/farm-world",
    },
    {
        "item": "Коллекционные собаки",
        "brand": "Schleich",
        "name": "Schleich Farm World Dog",
        "series": "Farm World",
        "description": (
            "Раскрашенная вручную фигурка собаки из серии Farm World."
        ),
        "official_url": "https://us.schleich-s.com/collections/farm-world",
    },
    {
        "item": "Коллекционные мишки",
        "brand": "Steiff",
        "name": "Steiff Teddy Bear",
        "series": "Teddy bears",
        "description": (
            "Плюшевый медведь ручной работы из коллекционной линейки Steiff."
        ),
        "official_url": (
            "https://www.steiff.com/en/exclusive-world-of-collectors/"
            "limited-edition/teddy-bears"
        ),
    },
    {
        "item": "Фигурки blind box",
        "brand": "Pop Mart",
        "name": "SKULLPANDA",
        "series": "SKULLPANDA",
        "description": (
            "Коллекционная фигурка в закрытой коробке (blind box) "
            "от Pop Mart."
        ),
        "official_url": "https://www.popmart.com/us/collection/2/skullpanda",
    },
    {
        "item": "Фигурки супергероев",
        "brand": "Funko",
        "name": "Funko Pop! Marvel",
        "series": "Pop! Marvel",
        "description": (
            "Винтовая фигурка персонажа Marvel в стиле Pop! "
            "с коллекционной упаковкой."
        ),
        "official_url": "https://funko.com/",
    },
    {
        "item": "Gundam",
        "brand": "Bandai",
        "name": "HG 1/144 RX-78-2 Gundam",
        "series": "High Grade",
        "description": (
            "Сборная пластиковая модель мобильного костюма RX-78-2 "
            "в масштабе 1:144."
        ),
        "official_url": "https://gundam-official.com/",
    },
    {
        "item": "Динозавры",
        "brand": "Schleich",
        "name": "Schleich Dinosaurs T-Rex",
        "series": "Dinosaurs",
        "description": (
            "Раскрашенная вручную фигурка тираннозавра из серии Dinosaurs."
        ),
        "official_url": "https://us.schleich-s.com/collections/dinosaurs",
    },
    {
        "item": "Инопланетные фигурки",
        "brand": "Funko",
        "name": "Funko Pop! Alien",
        "series": "Pop! Movies",
        "description": (
            "Винтовая фигурка ксеноморфа из кинофраншизы «Чужой» "
            "в стиле Pop!."
        ),
        "official_url": "https://funko.com/",
    },
    {
        "item": "Фигурки-грибочки",
        "brand": "Jazwares",
        "name": "Enid the Neon Yellow Mushroom",
        "series": "Nature Squad",
        "description": (
            "Мягкая коллекционная игрушка-гриб Enid из серии Squishmallows "
            "размером 12 дюймов."
        ),
        "official_url": (
            "https://shop.jazwares.com/products/"
            "squishmallows-enid-neon-yellow-mushroom"
        ),
    },
    {
        "item": "Игрушки-акулы",
        "brand": "Jazwares",
        "name": "Mav the Blue Shark Holding Ice Cream",
        "series": "Original Squishmallows",
        "description": (
            "Мягкая коллекционная игрушка-акула Mav с мороженым "
            "из серии Squishmallows размером 20 дюймов."
        ),
        "official_url": (
            "https://shop.jazwares.com/products/"
            "squishmallows-mav-the-blue-shark-holding-ice-cream"
        ),
    },
    {
        "item": "Модели поездов",
        "brand": "BRIO",
        "name": "BRIO World Railway Starter Set",
        "series": "BRIO World",
        "description": (
            "Деревянный набор железной дороги с поездом, вагонами "
            "и элементами пути."
        ),
        "official_url": "https://en.wikipedia.org/wiki/Brio_(company)",
    },
    {
        "item": "Игрушечные скутеры",
        "brand": "Micro",
        "name": "Micro Mini Deluxe Scooter",
        "series": "Mini",
        "description": (
            "Трёхколёсный самокат для детей с регулируемой ручкой "
            "и наклонным управлением."
        ),
        "official_url": "https://microkickboard.com/",
    },
    {
        "item": "Конструкторы",
        "brand": "LEGO",
        "name": "LEGO Classic",
        "series": "Classic",
        "description": (
            "Наборы конструктора с базовыми деталями разных цветов "
            "для свободной сборки."
        ),
        "official_url": "https://en.wikipedia.org/wiki/Lego",
    },
    {
        "item": "Кукольные домики",
        "brand": "Playmobil",
        "name": "Playmobil Large Dollhouse",
        "series": "Dollhouse",
        "description": (
            "Большой игровой домик с фигурками и аксессуарами "
            "для сюжетной игры."
        ),
        "official_url": (
            "https://www.playmobil.com/en-us/large-dollhouse/70205.html"
        ),
    },
    {
        "item": "Squishy-пельмени",
        "brand": "Jazwares",
        "name": "Dash the Winking White Dumpling",
        "series": "Original Squishmallows",
        "description": (
            "Мягкая коллекционная игрушка-пельмень Dash "
            "из серии Squishmallows размером 8 дюймов."
        ),
        "official_url": (
            "https://shop.jazwares.com/products/"
            "squishmallows-8-inch-dash-winking-white-dumpling"
        ),
    },
    {
        "item": "Гоночные машинки",
        "brand": "Mattel",
        "name": "Hot Wheels Racing Car",
        "series": "Hot Wheels",
        "description": (
            "Коллекционная модель гоночного автомобиля масштаба 1:64."
        ),
        "official_url": "https://shop.mattel.com/collections/hot-wheels",
    },
    {
        "item": "Коллекционные миниатюры",
        "brand": "ZURU",
        "name": "Mini Brands",
        "series": "Mini Brands",
        "description": (
            "Коллекционные миниатюрные копии товаров в закрытых "
            "капсулах-сюрпризах."
        ),
        "official_url": "https://zurutoys.com/en-US/brands/mini-brands",
    },
]

TREND_START = date(2021, 12, 5)
TREND_WEEKS = 262

TREND_METRIC = "illustrative_interest_index"
TREND_UNIT = "synthetic_relative_index_0_100"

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
            f"Товарная тема каталога: {item_name}",
            "Коллекционные фигурки и игрушки",
        ),
    )
    row = connection.execute(
        "SELECT id FROM tracked_items WHERE name = ?",
        (item_name,),
    ).fetchone()
    return row["id"]


def _remove_legacy_demo_catalog(connection):
    """Удаляет синтетические товары и цены предыдущей версии каталога.

    Сначала удаляются предложения демонстрационного источника (их цены
    удаляются каскадно), затем — товары, у которых не осталось ни одного
    предложения. Модели из текущего каталога и пользовательские данные
    сохраняются.
    """
    legacy_source = connection.execute(
        "SELECT id FROM sources WHERE name = ?",
        (LEGACY_DEMO_SOURCE,),
    ).fetchone()

    if legacy_source is None:
        return

    legacy_source_id = legacy_source["id"]

    legacy_product_ids = [
        row["product_id"]
        for row in connection.execute(
            "SELECT DISTINCT product_id FROM offers WHERE source_id = ?",
            (legacy_source_id,),
        ).fetchall()
    ]

    connection.execute(
        "DELETE FROM offers WHERE source_id = ?",
        (legacy_source_id,),
    )

    catalog_names = {product["name"] for product in CATALOG_PRODUCTS}
    for product_id in legacy_product_ids:
        product = connection.execute(
            "SELECT name FROM products WHERE id = ?",
            (product_id,),
        ).fetchone()

        if product is None or product["name"] in catalog_names:
            continue

        remaining_offers = connection.execute(
            "SELECT COUNT(*) FROM offers WHERE product_id = ?",
            (product_id,),
        ).fetchone()[0]

        if remaining_offers == 0:
            connection.execute(
                "DELETE FROM products WHERE id = ?",
                (product_id,),
            )

    connection.execute(
        "DELETE FROM sources WHERE id = ?",
        (legacy_source_id,),
    )


def _add_product(connection, product_data):
    item_id = _ensure_tracked_item(connection, product_data["item"])

    connection.execute(
        """
        INSERT OR IGNORE INTO products
            (tracked_item_id, name, brand, series, description, official_url)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            item_id,
            product_data["name"],
            product_data.get("brand"),
            product_data.get("series"),
            product_data.get("description"),
            product_data.get("official_url"),
        ),
    )

    # Для уже существующей записи обновляем справочные сведения,
    # не создавая дубликат.
    connection.execute(
        """
        UPDATE products
        SET brand = ?, series = ?, description = ?, official_url = ?
        WHERE tracked_item_id = ? AND name = ?
        """,
        (
            product_data.get("brand"),
            product_data.get("series"),
            product_data.get("description"),
            product_data.get("official_url"),
            item_id,
            product_data["name"],
        ),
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

    # Пересоздаём только демонстрационные ряды этого источника.
    connection.execute(
        "DELETE FROM popularity_observations WHERE source_id = ?",
        (source_id,),
    )

    item_names = [product["item"] for product in CATALOG_PRODUCTS]

    for item_index, item_name in enumerate(item_names):
        tracked_item_id = _ensure_tracked_item(connection, item_name)
        profile, center, amplitude, baseline = TREND_PROFILES[item_name]
        phase = item_index * 0.63

        for week in range(TREND_WEEKS):
            observed_at = (TREND_START + timedelta(days=7 * week)).isoformat()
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
            _remove_legacy_demo_catalog(connection)

            for product_data in CATALOG_PRODUCTS:
                _add_product(connection, product_data)

            _seed_illustrative_interest(connection)

    finally:
        connection.close()

    print("Реальный каталог из 30 моделей успешно добавлен.")
    print("Цены и предложения продавцов не добавлялись: их нужно внести отдельно.")
    print("Демонстрационные кривые интереса созданы отдельно от фактических данных.")


if __name__ == "__main__":
    seed_database()

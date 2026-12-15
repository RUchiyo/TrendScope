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
    {
        "item": "Molly",
        "brand": "Pop Mart",
        "name": "MEGA SPACE MOLLY 400% Stitch",
        "series": "Molly",
        "description": "Коллекционная фигурка MEGA SPACE MOLLY 400% Stitch из официальной линейки Pop Mart Molly.",
        "official_url": "https://www.popmart.com/us/collection/6/molly",
    },
    {
        "item": "Dimoo",
        "brand": "Pop Mart",
        "name": "DIMOO WORLD x DIMOO Series Figures",
        "series": "Dimoo",
        "description": "Коллекционная blind box-фигурка Dimoo из официальной линейки Pop Mart Dimoo.",
        "official_url": "https://www.popmart.com/us/collection/10/dimoo",
    },
    {
        "item": "Crybaby",
        "brand": "Pop Mart",
        "name": "CRYBABY x Powerpuff Girls Series Figures",
        "series": "Crybaby",
        "description": "Коллекционная blind box-фигурка Crybaby из официальной линейки Pop Mart Crybaby.",
        "official_url": "https://www.popmart.com/us/collection/12/crybaby",
    },
    {
        "item": "Hirono",
        "brand": "Pop Mart",
        "name": "Hirono The Other One Series Figures",
        "series": "Hirono",
        "description": "Коллекционная blind box-фигурка Hirono из официальной линейки Pop Mart Hirono.",
        "official_url": "https://www.popmart.com/us/collection/33/hirono",
    },
    {
        "item": "Pucky",
        "brand": "Pop Mart",
        "name": "Pucky Roly-Poly Kitty Series Vinyl Plush Blind Box",
        "series": "Pucky",
        "description": "Коллекционная vinyl plush blind box-фигурка Pucky из официальной линейки Pop Mart Pucky.",
        "official_url": "https://www.popmart.com/us/collection/8/pucky",
    },
    {
        "item": "Disney Blind Box",
        "brand": "Pop Mart",
        "name": "Disney Mickey Family Cute Together Keychain Series Figures",
        "series": "Disney",
        "description": "Коллекционная blind box-фигурка Disney из официальной линейки Pop Mart Disney.",
        "official_url": "https://www.popmart.com/us/collection/16/disney",
    },
    {
        "item": "Tamagotchi",
        "brand": "Bandai",
        "name": "Original Tamagotchi",
        "series": "Original Tamagotchi",
        "description": "Электронная игрушка Original Tamagotchi от Bandai - классический виртуальный питомец.",
        "official_url": "https://tamagotchi-official.com/us/series/original/",
    },
    {
        "item": "Pokemon Plush",
        "brand": "Pokemon",
        "name": "Poke Plush (Pokemon Center)",
        "series": "Pokemon Plush",
        "description": "Официальная мягкая игрушка Pokemon из линейки Poke Plush на Pokemon Center.",
        "official_url": "https://www.pokemoncenter.com/category/plush",
    },
    {
        "item": "Monopoly",
        "brand": "Hasbro",
        "name": "Monopoly Board Game",
        "series": "Monopoly",
        "description": "Классическая настольная игра Monopoly от Hasbro в официальной линейке бренда.",
        "official_url": "https://monopoly.hasbro.com/en-us",
    },
    {
        "item": "UNO",
        "brand": "Mattel",
        "name": "UNO Card Game",
        "series": "UNO",
        "description": "Классическая карточная игра UNO от Mattel в официальном портфеле бренда.",
        "official_url": "https://corporate.mattel.com/brand-portfolio/uno",
    },
    {
        "item": "Play-Doh",
        "brand": "Hasbro",
        "name": "Play-Doh Modeling Compound",
        "series": "Play-Doh",
        "description": "Набор массы для лепки Play-Doh от Hasbro из официальной линейки бренда.",
        "official_url": "https://playdoh.hasbro.com/en-us",
    },
    {
        "item": "Nerf",
        "brand": "Hasbro",
        "name": "Nerf N Series Blaster",
        "series": "Nerf N Series",
        "description": "Бластер Nerf из линейки N Series на официальном сайте Hasbro.",
        "official_url": "https://nerf.hasbro.com/en-us",
    },
    {
        "item": "My Little Pony",
        "brand": "Hasbro",
        "name": "My Little Pony Figure",
        "series": "My Little Pony",
        "description": "Игрушка My Little Pony из официальной линейке Hasbro.",
        "official_url": "https://mylittlepony.hasbro.com/en-us",
    },
    {
        "item": "Barbie",
        "brand": "Mattel",
        "name": "Barbie Doll",
        "series": "Barbie",
        "description": "Кукла Barbie из официального портфеля бренда Mattel.",
        "official_url": "https://shop.mattel.com/collections/barbie",
    },
    {
        "item": "Fisher-Price Little People",
        "brand": "Fisher-Price",
        "name": "Little People Playset",
        "series": "Little People",
        "description": "Игровой набор Fisher-Price Little People для детей из официальной линейки бренда.",
        "official_url": "https://www.fisher-price.com/en-us/shop/brands/little-people",
    },
    {
        "item": "LEGO City",
        "brand": "LEGO",
        "name": "LEGO City Set",
        "series": "LEGO City",
        "description": "Набор LEGO City из официальной линейки городских конструкторов LEGO.",
        "official_url": "https://www.lego.com/en-us/themes/city",
    },
    {
        "item": "LEGO Star Wars",
        "brand": "LEGO",
        "name": "LEGO Star Wars Set",
        "series": "LEGO Star Wars",
        "description": "Набор LEGO Star Wars из официальной линейки конструктора LEGO.",
        "official_url": "https://www.lego.com/en-us/themes/star-wars",
    },
    {
        "item": "LEGO Technic",
        "brand": "LEGO",
        "name": "LEGO Technic Set",
        "series": "LEGO Technic",
        "description": "Набор LEGO Technic из официальной линейки технических конструкторов LEGO.",
        "official_url": "https://www.lego.com/en-us/themes/technic",
    },
    {
        "item": "Rubik's Cube",
        "brand": "Spin Master",
        "name": "Rubik's Cube 3x3",
        "series": "Rubik's",
        "description": "Классическая головоломка Rubik's Cube 3x3 (официальный продукт Rubik's).",
        "official_url": "https://www.rubiks.com/en-us/products/rubiks-cube-3x3",
    },
    {
        "item": "Instax Mini 12",
        "brand": "Fujifilm",
        "name": "instax mini 12 Instant Camera",
        "series": "instax mini",
        "description": "Моментальная камера Fujifilm instax mini 12 из официальной линейки instax.",
        "official_url": "https://instax.com/mini12/en/",
    },
    {
        "item": "Polaroid Now",
        "brand": "Polaroid",
        "name": "Polaroid Now Generation 2 Instant Camera",
        "series": "Polaroid Now",
        "description": "Моментальная камера Polaroid Now Generation 2 из официальной линейки Polaroid.",
        "official_url": "https://us.polaroid.com/collections/instant-cameras",
    },
    {
        "item": "Casio G-SHOCK DW-5600",
        "brand": "Casio",
        "name": "G-SHOCK DW-5600UE-1V",
        "series": "G-SHOCK 5600",
        "description": "Классические часы Casio G-SHOCK DW-5600UE-1V из официальной линейки 5600.",
        "official_url": "https://www.casio.com/us/watches/gshock/product.DW-5600UE-1V/",
    },
    {
        "item": "Hello Kitty",
        "brand": "Sanrio",
        "name": "Hello Kitty Plush",
        "series": "Hello Kitty",
        "description": "Официальный плюшевый товар Hello Kitty из коллекции Sanrio.",
        "official_url": "https://www.sanrio.com/collections/hello-kitty",
    },
    {
        "item": "Mega Pokemon",
        "brand": "Mega Brands",
        "name": "Mega Pokemon Building Set",
        "series": "Mega Pokemon",
        "description": "Конструктор Mega Pokemon от Mega Brands (Mattel) из официальной линейки.",
        "official_url": "https://shop.mattel.com/collections/mega",
    },
    {
        "item": "Ravensburger Puzzle",
        "brand": "Ravensburger",
        "name": "Ravensburger Jigsaw Puzzle",
        "series": "Ravensburger Puzzle",
        "description": "Пазл Ravensburger из официальной линейки jigsaw puzzles.",
        "official_url": "https://www.ravensburger.us/en-US/products/jigsaw-puzzles",
    },
    {
        "item": "Squishmallows Original",
        "brand": "Squishmallows",
        "name": "Squishmallows Original Plush",
        "series": "Squishmallows Original",
        "description": "Официальная мягкая игрушка Squishmallows Original из коллекции Jazwares.",
        "official_url": "https://shop.jazwares.com/pages/squishmallows",
    },
    {
        "item": "Funko Bitty Pop!",
        "brand": "Funko",
        "name": "Bitty Pop! Collectible",
        "series": "Bitty Pop!",
        "description": "Мини-фигурка Funko Bitty Pop! из официальной линейки Funko.",
        "official_url": "https://funko.com/bitty-pop.html",
    },
    {
        "item": "Nanoblock",
        "brand": "Kawada",
        "name": "nanoblock Building Kit",
        "series": "nanoblock",
        "description": "Микро-конструктор nanoblock от Kawada из официальной линейки наборов.",
        "official_url": "https://www.nanoblock.us/",
    },
    {
        "item": "Magic: The Gathering",
        "brand": "Wizards of the Coast",
        "name": "Magic: The Gathering Booster Pack",
        "series": "Magic: The Gathering",
        "description": "Бустер/продукт Magic: The Gathering от Wizards of the Coast (официальный бренд).",
        "official_url": "https://magic.wizards.com/en/products",
    },
    {
        "item": "Pokemon Trading Card Game",
        "brand": "Pokemon",
        "name": "Pokemon TCG Product",
        "series": "Pokemon TCG",
        "description": "Официальный продукт Pokemon Trading Card Game из линейки Pokemon TCG.",
        "official_url": "https://www.pokemon.com/us/pokemon-tcg",
    }]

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

    "Molly": ("steady", 110, 9, 0.01),
    "Dimoo": ("rise", 126, 13, 0.03),
    "Crybaby": ("spike", 136, 18, 0.04),
    "Hirono": ("rise", 142, 14, 0.03),
    "Pucky": ("seasonal", 118, 11, 0.02),
    "Disney Blind Box": ("steady", 104, 8, 0.01),
    "Tamagotchi": ("comeback", 150, 16, 0.03),
    "Pokemon Plush": ("steady", 98, 9, 0.01),
    "Monopoly": ("seasonal", 112, 12, 0.02),
    "UNO": ("steady", 108, 8, 0.01),
    "Play-Doh": ("steady", 106, 7, 0.01),
    "Nerf": ("seasonal", 120, 13, 0.02),
    "My Little Pony": ("comeback", 132, 12, 0.02),
    "Barbie": ("spike", 140, 17, 0.04),
    "Fisher-Price Little People": ("steady", 100, 6, 0.01),
    "LEGO City": ("steady", 96, 8, 0.01),
    "LEGO Star Wars": ("seasonal", 114, 11, 0.02),
    "LEGO Technic": ("steady", 102, 9, 0.01),
    "Rubik's Cube": ("comeback", 146, 14, 0.03),
    "Instax Mini 12": ("spike", 134, 16, 0.04),
    "Polaroid Now": ("rise", 128, 12, 0.03),
    "Casio G-SHOCK DW-5600": ("steady", 116, 9, 0.01),
    "Hello Kitty": ("steady", 94, 8, 0.01),
    "Mega Pokemon": ("rise", 138, 11, 0.03),
    "Ravensburger Puzzle": ("seasonal", 122, 10, 0.02),
    "Squishmallows Original": ("rise", 130, 14, 0.03),
    "Funko Bitty Pop!": ("spike", 144, 16, 0.04),
    "Nanoblock": ("steady", 124, 9, 0.01),
    "Magic: The Gathering": ("seasonal", 148, 12, 0.02),
    "Pokemon Trading Card Game": ("spike", 152, 18, 0.05),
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

    print(f"Реальный каталог из {len(CATALOG_PRODUCTS)} моделей успешно добавлен.")
    print("Цены и предложения продавцов не добавлялись: их нужно внести отдельно.")
    print("Демонстрационные кривые интереса созданы отдельно от фактических данных.")


if __name__ == "__main__":
    seed_database()

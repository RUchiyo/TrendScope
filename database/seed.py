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

# 60 товарных тем и 62 модельные карточки. Три линейки Labubu
# представлены отдельно, но используют одну общую тему поискового интереса.
# Для каждой модели указаны бренд, серия, описание и страница источника:
# производителя либо справочный ресурс, если страницы SKU нет.
CATALOG_PRODUCTS = [
    {
        "item": "Labubu",
        "brand": "Pop Mart",
        "name": "THE MONSTERS - Exciting Macaron Vinyl Face Blind Box",
        "series": "THE MONSTERS - Exciting Macaron",
        "description": "Коллекционная фигурка Labubu в формате vinyl face blind box из серии Exciting Macaron.",
        "official_url": "https://www.popmart.com/us/products/675/the-monsters-exciting-macaron-vinyl-face-blind-box",
    },
    {
        "item": "Labubu",
        "brand": "Pop Mart",
        "name": "THE MONSTERS - Have a Seat Vinyl Plush Blind Box",
        "series": "THE MONSTERS - Have a Seat",
        "description": "Коллекционная плюшевая фигурка Labubu в формате blind box из серии Have a Seat.",
        "official_url": "https://www.popmart.com/us/products/1372/the-monsters-have-a-seat-vinyl-plush-blind-box",
    },
    {
        "item": "Labubu",
        "brand": "Pop Mart",
        "name": "THE MONSTERS Big into Energy Series - Vinyl Plush Pendant Blind Box",
        "series": "THE MONSTERS - Big into Energy",
        "description": "Коллекционный плюшевый брелок Labubu в формате blind box из серии Big into Energy.",
        "official_url": "https://www.popmart.com/us/products/2155/the-monsters-big-into-energy-series-vinyl-plush-pendant-blind-box",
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
        "item": "REDMI Buds 6 Play",
        "brand": "Xiaomi",
        "name": "REDMI Buds 6 Play Wireless Earbuds",
        "series": "REDMI Buds",
        "description": "Компактные беспроводные TWS-наушники с зарядным кейсом, Bluetooth 5.4 и защитой IPX4.",
        "official_url": "https://www.mi.com/global/product/redmi-buds-6-play/",
    },
    {
        "item": "Fuggler Mini Fuggmutts",
        "brand": "ZURU",
        "name": "Fuggler Mini Fuggmutts 5-Inch Keyring",
        "series": "Fuggler Mini Fuggmutts",
        "description": "Коллекционный плюшевый брелок размером 5 дюймов (около 12 см); в blind bag одна из семи разновидностей, есть редкий вариант.",
        "official_url": "https://zurutoys.com/en-US/products/fuggler-mini-fuggmutts-5-inch-keyring-157134",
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
        "item": "Mini Brands Really Works Vinyl",
        "brand": "ZURU",
        "name": "Mini Brands Really Works Vinyl Playset Series 1",
        "series": "Really Works Vinyl",
        "description": (
            "Компактная миниатюра проигрывателя, который действительно "
            "вращает пластинку; в наборе мини-винил и подставка. "
            "Размер упаковки около 13,2 × 9,2 × 14,1 см, вес 320 г."
        ),
        "official_url": "https://zurutoys.com/en-US/products/mini-brands-really-works-vinyl-playset-series-1-77794",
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
        "item": "Furby Furblets Derpy Tiger",
        "brand": "Hasbro",
        "name": "Furby Furblets KPop Demon Hunters Derpy Tiger",
        "series": "KPop Demon Hunters Furblets",
        "description": "Миниатюрная интерактивная игрушка Furby с клипсой для рюкзака, тематическим аксессуаром и более чем 45 звуковыми эффектами.",
        "official_url": "https://newsroom.hasbro.com/news-releases/news-release-details/hasbro-unveils-kpop-demon-hunters-toy-line",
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
        "item": "Soundcore Select 4 Go",
        "brand": "soundcore (Anker)",
        "name": "soundcore Select 4 Go Bluetooth Speaker",
        "series": "Select",
        "description": "Компактная портативная Bluetooth-колонка с ремешком и защитой от воды для повседневного использования.",
        "official_url": "https://www.soundcore.com/eu/products/a31x1-select-4-go-bluetooth-speaker?variant=55770466189699",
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
        "item": "Furby Minis",
        "brand": "Hasbro",
        "name": "Furby Minis Surprise 2-Pack Series 2",
        "series": "Furby Minis Series 2",
        "description": "Коллекционный blind bag с двумя фигурками Furby размером около 1 дюйма; во второй серии 24 персонажа, рекомендованная цена выпуска — $3.99 за пару.",
        "official_url": "https://newsroom.hasbro.com/static-files/bd7a8f8c-7280-468e-b732-1e39efae6f4c#page=14",
    },
    {
        "item": "Logitech Pebble Mouse 2",
        "brand": "Logitech",
        "name": "Pebble Mouse 2 M350s Wireless Mouse",
        "series": "Pebble",
        "description": "Небольшая беспроводная Bluetooth-мышь с тонким корпусом и тихими нажатиями.",
        "official_url": "https://www.logitech.com/en-eu/shop/p/pebble-2-m350s-wireless-mouse.910-007015",
    },
    {
        "item": "Phomemo D30",
        "brand": "Phomemo",
        "name": "Phomemo D30 Portable Bluetooth Home Label Maker",
        "series": "D30",
        "description": "Компактный Bluetooth-термопринтер этикеток размером 131,5 × 75 × 29 мм и весом около 153 г; работает без чернил.",
        "official_url": "https://eu.phomemo.com/products/d30-label-maker",
    },
    {
        "item": "Xiaomi Smart Band 10",
        "brand": "Xiaomi",
        "name": "Xiaomi Smart Band 10",
        "series": "Smart Band",
        "description": "Компактный носимый фитнес-браслет с AMOLED-экраном и набором повседневных функций.",
        "official_url": "https://www.mi.com/nl/product/xiaomi-smart-band-10/",
    },
    {
        "item": "Anker Nano Charger",
        "brand": "Anker",
        "name": "Anker Nano Charger (30W)",
        "series": "Nano",
        "description": "Компактное USB-C зарядное устройство мощностью до 30 Вт для смартфонов и небольших устройств.",
        "official_url": "https://www.anker.com/products/a2147",
    },
    {
        "item": "Xiaomi 22.5W Power Bank",
        "brand": "Xiaomi",
        "name": "Xiaomi 22.5W Power Bank 10000mAh",
        "series": "Xiaomi Power Bank",
        "description": "Компактный внешний аккумулятор Xiaomi ёмкостью 10 000 мА·ч с быстрой зарядкой мощностью до 22,5 Вт.",
        "official_url": "https://www.mi.com/es/item/3223700668",
    },
    {
        "item": "Squishmallows Clips",
        "brand": "Jazwares",
        "name": "3.5-Inch Pookems the Blue Yeti Clip",
        "series": "Squishmallows Clips",
        "description": "Небольшая плюшевая коллекционная подвеска размером 3,5 дюйма с креплением для рюкзака или бутылки.",
        "official_url": "https://shop.jazwares.com/products/squishmallows-pookems-the-blue-yeti-clip",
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
        "item": "UGREEN Nexode 30W",
        "brand": "UGREEN",
        "name": "UGREEN Nexode 30W USB-C Charger",
        "series": "Nexode",
        "description": "Компактное GaN-зарядное устройство USB-C мощностью до 30 Вт.",
        "official_url": "https://eu.ugreen.com/collections/gan-chargers",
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
        "item": "Pokémon Sitting Cuties",
        "brand": "The Pokémon Company",
        "name": "Pokémon Sitting Cuties Mini Plush",
        "series": "Sitting Cuties",
        "description": "Небольшие плюшевые фигурки Pokémon с утяжелителем, созданные как компактные коллекционные предметы и подарки.",
        "official_url": "https://www.pokemon.com/uk/pokemon-news/buddy-up-with-sitting-cuties-at-the-pokemon-center",
    },
    {
        "item": "Monopoly Deal",
        "brand": "Hasbro",
        "name": "Monopoly Deal Card Game",
        "series": "Monopoly Deal",
        "description": "Компактная карточная версия Monopoly: 110 карт, партия занимает около 15 минут; удобный формат вместо большой настольной игры.",
        "official_url": "https://instructions.hasbro.com/en-us/instruction/monopoly-deal-card-game-instructions",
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
        "item": "5 Surprise A-Lot-A Axolotls",
        "brand": "ZURU",
        "name": "5 Surprise A-Lot-A Axolotls Single Capsule",
        "series": "A-Lot-A Axolotls",
        "description": (
            "Небольшая капсула-сюрприз с одной мини-фигуркой аксолотля, "
            "аксессуарами и кинетическим песком. Размер упаковки "
            "9,5 × 9,5 × 9,5 см, вес около 155 г."
        ),
        "official_url": "https://zurutoys.com/en-GB/products/5-surprise-a-lot-a-axolotls-77623",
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
        "item": "Антистресс-пельмень",
        "brand": "Разные производители",
        "name": "Mystery Dumpling Squish Toy",
        "series": "Mystery Dumpling",
        "description": "Небольшая мягкая игрушка-сквиш в форме пельменя. В каталоге собраны предложения разных продавцов Wildberries.",
        "official_url": "https://www.wildberries.ru/catalog/1388877628/detail.aspx",
    },
    {
        "item": "Fisher-Price Little People",
        "brand": "Fisher-Price",
        "name": "Little People Community Single Figure Assortment",
        "series": "Little People Community Figures",
        "description": "Ассортимент отдельных мини-фигурок Little People высотой около 2,5 дюйма; вместо крупного игрового набора в каталоге представлена одна небольшая фигурка.",
        "official_url": "https://m.service.mattel.com/us/Technical/productDetail?prodno=JRK10&siteid=27",
    },
    {
        "item": "Teenie NeeDoh",
        "brand": "Schylling",
        "name": "Teenie NeeDoh Sensory Toy",
        "series": "Teenie NeeDoh",
        "description": "Миниатюрная мягкая игрушка-антистресс из линейки NeeDoh.",
        "official_url": "https://schylling.com/brand/needoh/",
    },
    {
        "item": "KPop Demon Hunters Cards",
        "brand": "KAYOU",
        "name": "KPop Demon Hunters Collectible Trading Cards — Energy Edition Series 2",
        "series": "Energy Edition Series 2",
        "description": "Коллекционные карточки по KPop Demon Hunters; серия 2 выпущена в ноябре 2026 года.",
        "official_url": "https://www.kayouofficial.com/en-US/series/series-41jmupca",
    },
    {
        "item": "KPop Demon Hunters Keychains",
        "brand": "Mattel",
        "name": "Hello Friend Mini Collectible Keychain Figures",
        "series": "KPop Demon Hunters",
        "description": "Небольшие коллекционные фигурки-брелоки по KPop Demon Hunters из линейки Mattel.",
        "official_url": "https://shop.mattel.com/products/kpop-demon-hunters-hello-friend-mini-collectible-keychain-figures-jrn57",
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
        "item": "NeeDoh Nice Cube",
        "brand": "Schylling",
        "name": "NeeDoh Nice Cube",
        "series": "NeeDoh",
        "description": "Компактная сенсорная игрушка-антистресс в форме кубика; небольшой предмет для коллекции и ежедневного использования.",
        "official_url": "https://schylling.com/product/needoh-nice-cube/",
    },
    {
        "item": "NeeDoh Nice Cube Swirl",
        "brand": "Schylling",
        "name": "NeeDoh Nice Cube Swirl",
        "series": "NeeDoh",
        "description": "Мраморная версия небольшой сенсорной игрушки Nice Cube с уникальным цветовым рисунком.",
        "official_url": "https://schylling.com/product/needoh-nice-cube-swirl/",
    },
    {
        "item": "NeeDoh Nice Ice Baby",
        "brand": "Schylling",
        "name": "NeeDoh Nice Ice Baby",
        "series": "NeeDoh",
        "description": "Карманная мини-версия сенсорного кубика NeeDoh размером около одного дюйма.",
        "official_url": "https://schylling.com/product/needoh-nice-ice-baby/",
    },
    {
        "item": "Hello Kitty Keychain",
        "brand": "Sanrio",
        "name": "Hello Kitty Plush Mascot Keychain",
        "series": "Hello Kitty Keychains",
        "description": "Небольшая плюшевая подвеска Hello Kitty с креплением для ключей или сумки из официальной коллекции Sanrio.",
        "official_url": "https://www.sanrio.com/collections/keychains",
    },
    {
        "item": "Furby Furblets Saja Boy Demon",
        "brand": "Hasbro",
        "name": "Furby Furblets KPop Demon Hunters Saja Boy Demon",
        "series": "KPop Demon Hunters Furblets",
        "description": "Компактная интерактивная мини-игрушка Furby с тематическим аксессуаром и клипсой для переноски.",
        "official_url": "https://newsroom.hasbro.com/news-releases/news-release-details/hasbro-unveils-kpop-demon-hunters-toy-line",
    },
    {
        "item": "Clickeez",
        "brand": "Goliath",
        "name": "Clickeez Series 3 Bubble Pops Collectible Fidget Keycap",
        "series": "Series 3 Bubble Pops",
        "description": "Небольшая коллекционная игрушка-антистресс в виде кликающего кейкапа на механическом переключателе; серия 3 добавляет более 70 персонажей, а отдельные элементы можно соединять и носить как брелок.",
        "official_url": "https://clickeez.net/",
    },
    {
        "item": "Squish-a-longs",
        "brand": "Jazwares",
        "name": "Squish-a-longs Mini-Squish Collectibles",
        "series": "Squish-a-longs",
        "description": "Коллекционные мини-фигурки Mini-Squish размером около одного дюйма из линейки Squishmallows.",
        "official_url": "https://shop.jazwares.com/pages/squishalongs",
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
        "item": "Pokémon TCG Booster Pack",
        "brand": "The Pokémon Company",
        "name": "Pokémon TCG: 30th Celebration Booster Pack",
        "series": "30th Celebration",
        "description": (
            "Отдельный бустер юбилейного выпуска Pokémon TCG: 30th Celebration. "
            "В коллекции выпуска представлены 30 вариантов редкой карты Пикачу."
        ),
        "official_url": "https://press.pokemon.com/en/MEDIA-ALERT-Pokemon-Trading-Card-Game-30th-Celebration-Expansion-Launc",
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
    "REDMI Buds 6 Play": ("steady", 118, 9, 8),
    "Fuggler Mini Fuggmutts": ("growth", 205, 51, 5),
    "Hot Wheels": ("seasonal", 115, 18, 30),
    "Matchbox": ("stable", 100, 11, 16),
    "Beyblade X": ("viral", 231, 66, 3),
    "Mini Brands Really Works Vinyl": ("rise", 238, 22, 3),
    "Фэнтезийные драконы": ("cyclic", 95, 22, 12),
    "Furby Furblets Derpy Tiger": ("declining", 75, 22, 5),
    "Коллекционные кошки": ("seasonal", 145, 22, 18),
    "Коллекционные собаки": ("stable", 110, 13, 17),
    "Soundcore Select 4 Go": ("growth", 170, 15, 5),
    "Фигурки blind box": ("viral", 215, 58, 4),
    "Фигурки супергероев": ("cyclic", 170, 23, 16),
    "Gundam": ("stable", 155, 16, 20),
    "Динозавры": ("seasonal", 92, 24, 16),
    "Инопланетные фигурки": ("emerging", 235, 54, 2),
    "Furby Minis": ("cyclic", 125, 28, 8),
    "Logitech Pebble Mouse 2": ("steady", 138, 8, 12),
    "Phomemo D30": ("growth", 176, 21, 4),
    "Xiaomi Smart Band 10": ("steady", 154, 12, 9),
    "Anker Nano Charger": ("steady", 132, 7, 10),
    "Xiaomi 22.5W Power Bank": ("growth", 184, 13, 6),
    "Squishmallows Clips": ("viral", 246, 74, 2),
    "Гоночные машинки": ("cyclic", 150, 21, 17),
    "Коллекционные миниатюры": ("growth", 125, 27, 8),
    "UGREEN Nexode 30W": ("steady", 145, 8, 8),
    "Dimoo": ("rise", 126, 13, 0.03),
    "Crybaby": ("spike", 136, 18, 0.04),
    "Hirono": ("rise", 142, 14, 0.03),
    "Pucky": ("seasonal", 118, 11, 0.02),
    "Disney Blind Box": ("steady", 104, 8, 0.01),
    "Tamagotchi": ("comeback", 150, 16, 0.03),
    "Pokémon Sitting Cuties": ("steady", 98, 9, 0.01),
    "Monopoly Deal": ("seasonal", 112, 12, 0.02),
    "UNO": ("steady", 108, 8, 0.01),
    "Play-Doh": ("steady", 106, 7, 0.01),
    "5 Surprise A-Lot-A Axolotls": ("spike", 238, 24, 2),
    "My Little Pony": ("comeback", 132, 12, 0.02),
    "Антистресс-пельмень": ("spike", 242, 38, 2),
    "Fisher-Price Little People": ("steady", 100, 6, 0.01),
    "Teenie NeeDoh": ("steady", 201, 10, 5),
    "KPop Demon Hunters Cards": ("growth", 234, 28, 4),
    "KPop Demon Hunters Keychains": ("spike", 246, 31, 2),
    "Rubik's Cube": ("comeback", 146, 14, 0.03),
    "NeeDoh Nice Cube": ("spike", 242, 48, 4),
    "NeeDoh Nice Cube Swirl": ("rise", 214, 18, 3),
    "NeeDoh Nice Ice Baby": ("spike", 236, 26, 2),
    "Hello Kitty Keychain": ("steady", 94, 8, 0.01),
    "Furby Furblets Saja Boy Demon": ("rise", 138, 11, 0.03),
    "Clickeez": ("seasonal", 122, 10, 0.02),
    "Squish-a-longs": ("rise", 130, 14, 0.03),
    "Funko Bitty Pop!": ("spike", 144, 16, 0.04),
    "Nanoblock": ("steady", 124, 9, 0.01),
    "Magic: The Gathering": ("seasonal", 148, 12, 0.02),
    "Pokémon TCG Booster Pack": ("rise", 245, 21, 2),
}


def _synthetic_interest_value(week, profile, center, amplitude, baseline, phase):
    """Формирует условную кривую для демонстрации интерфейса."""
    if profile in ("viral", "spike"):
        width = 23 if profile == "viral" else 9
        curve = baseline + amplitude * exp(-((week - center) / width) ** 2)
    elif profile in ("growth", "rise"):
        width = 30 if profile == "growth" else 22
        curve = baseline + amplitude / (
            1 + exp(max(-60, min(60, -(week - center) / width)))
        )
    elif profile == "declining":
        curve = baseline + amplitude * exp(-week / max(35, center + 40))
    elif profile == "seasonal":
        curve = baseline + amplitude * (0.5 + 0.5 * sin(2 * pi * week / 52 + phase))
    elif profile == "cyclic":
        curve = baseline + amplitude * (0.5 + 0.5 * sin(2 * pi * week / 72 + phase))
    elif profile == "emerging":
        curve = baseline + amplitude / (
            1 + exp(max(-60, min(60, -(week - center) / 9)))
        )
    elif profile == "comeback":
        early_wave = amplitude * 0.22 * exp(-week / 55)
        return_wave = amplitude * 0.78 / (
            1 + exp(max(-60, min(60, -(week - center) / 10)))
        )
        curve = baseline + early_wave + return_wave
    elif profile == "steady":
        curve = baseline + amplitude * 0.16 * sin(2 * pi * week / 84 + phase)
    else:
        curve = baseline + amplitude * 0.48 + amplitude * 0.12 * sin(
            2 * pi * week / 84 + phase
        )

    noise = 2.2 * sin(week * 1.71 + phase) + 1.1 * cos(week * 0.39 + phase * 1.7)
    return round(max(0, min(100, curve + noise)), 1)


COMPACT_ELECTRONICS_ITEMS = {
    "REDMI Buds 6 Play",
    "Soundcore Select 4 Go",
    "Logitech Pebble Mouse 2",
    "Phomemo D30",
    "Xiaomi Smart Band 10",
    "Anker Nano Charger",
    "Xiaomi 22.5W Power Bank",
    "UGREEN Nexode 30W",
}


def _ensure_tracked_item(connection, item_name):
    category = (
        "Компактная электроника"
        if item_name in COMPACT_ELECTRONICS_ITEMS
        else "Небольшие игрушки и коллекционные товары"
    )
    connection.execute(
        """
        INSERT OR IGNORE INTO tracked_items
            (name, description, category)
        VALUES (?, ?, ?)
        """,
        (
            item_name,
            f"Товарная тема каталога: {item_name}",
            category,
        ),
    )
    connection.execute(
        "UPDATE tracked_items SET category = ? WHERE name = ?",
        (category, item_name),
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

    item_names = list(dict.fromkeys(product["item"] for product in CATALOG_PRODUCTS))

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
    print("Учебные цены добавляются отдельно и всегда помечаются как демонстрационные.")
    print("Демонстрационные кривые интереса созданы отдельно от фактических данных.")



DEMO_PRICE_SOURCE = "DEMO — учебные предложения TrendScope"

# Десять показательных модельных карточек. Значения условные и нужны только
# для демонстрации истории цены, сравнения продавцов и расчёта статистики.
DEMO_PRICE_PROFILES = (
    ("Labubu", "THE MONSTERS - Exciting Macaron Vinyl Face Blind Box", 2890),
    ("Pop It", "Pop It! Fidget Toy", 490),
    ("Spinner", "Classic Fidget Spinner", 390),
    ("Sonny Angel", "Sonny Angel Animal Series", 1190),
    ("Hot Wheels", "Hot Wheels Basic Car", 890),
    ("Beyblade X", "Beyblade X Starter Set", 2190),
    ("NeeDoh Nice Cube", "NeeDoh Nice Cube", 650),
    ("Tamagotchi", "Original Tamagotchi", 3190),
    ("REDMI Buds 6 Play", "REDMI Buds 6 Play Wireless Earbuds", 1590),
    ("Xiaomi Smart Band 10", "Xiaomi Smart Band 10", 3990),
)

_DEMO_WEEKLY_FACTORS = (
    1.035, 1.018, 1.026, 1.005, 0.991, 1.012,
    1.028, 1.004, 0.982, 0.997, 0.974, 0.989,
)


def seed_demo_price_observations():
    """Idempotently add dated, clearly flagged demo prices for ten showcase models."""
    initialize_database()
    connection = get_connection()
    inserted_offers = 0
    inserted_observations = 0
    missing_models = []

    try:
        with connection:
            connection.execute(
                """
                INSERT OR IGNORE INTO sources (name, url, description)
                VALUES (?, NULL, ?)
                """,
                (
                    DEMO_PRICE_SOURCE,
                    "Учебные условные цены для демонстрации карточек и графиков. "
                    "Это не предложения магазинов, не текущие рыночные котировки "
                    "и не подтверждённые цены продавцов.",
                ),
            )
            source_id = connection.execute(
                "SELECT id FROM sources WHERE name = ?",
                (DEMO_PRICE_SOURCE,),
            ).fetchone()["id"]

            start_date = date(2026, 9, 30)
            for item_index, (item_name, product_name, base_price) in enumerate(
                DEMO_PRICE_PROFILES
            ):
                product = connection.execute(
                    """
                    SELECT p.id
                    FROM products p
                    JOIN tracked_items ti ON ti.id = p.tracked_item_id
                    WHERE ti.name = ? AND p.name = ?
                    """,
                    (item_name, product_name),
                ).fetchone()

                if product is None:
                    missing_models.append(f"{item_name} / {product_name}")
                    continue

                product_id = product["id"]
                for seller_index, seller_factor in enumerate((0.94, 1.06)):
                    seller_code = f"seller-{seller_index + 1}"
                    external_id = f"demo-price-{product_id}-{seller_code}"
                    seller_name = (
                        "Учебный продавец А"
                        if seller_index == 0
                        else "Учебный продавец Б"
                    )
                    variant_name = (
                        "Учебный вариант А"
                        if seller_index == 0
                        else "Учебный вариант Б"
                    )
                    cursor = connection.execute(
                        """
                        INSERT OR IGNORE INTO offers (
                            product_id, source_id, external_id, seller, variant,
                            url, is_active, is_demo
                        )
                        VALUES (?, ?, ?, ?, ?, NULL, 1, 1)
                        """,
                        (
                            product_id,
                            source_id,
                            external_id,
                            seller_name,
                            variant_name,
                        ),
                    )
                    inserted_offers += max(cursor.rowcount, 0)

                    offer = connection.execute(
                        """
                        SELECT id FROM offers
                        WHERE source_id = ? AND external_id = ?
                        """,
                        (source_id, external_id),
                    ).fetchone()
                    if offer is None:
                        raise RuntimeError(
                            f"Не удалось сохранить учебное предложение: {external_id}"
                        )

                    offer_id = offer["id"]
                    for week, weekly_factor in enumerate(_DEMO_WEEKLY_FACTORS):
                        observed_at = (
                            start_date + timedelta(days=7 * week)
                        ).isoformat()
                        small_variation = 1 + (0.0025 * ((week + item_index) % 4 - 1.5))
                        price = round(
                            base_price
                            * seller_factor
                            * weekly_factor
                            * small_variation,
                            2,
                        )
                        existing = connection.execute(
                            """
                            SELECT id FROM price_observations
                            WHERE offer_id = ? AND observed_at = ?
                            """,
                            (offer_id, observed_at),
                        ).fetchone()
                        if existing is None:
                            connection.execute(
                                """
                                INSERT INTO price_observations (
                                    offer_id, price, currency, observed_at
                                )
                                VALUES (?, ?, 'RUB', ?)
                                """,
                                (offer_id, price, observed_at),
                            )
                            inserted_observations += 1

        if missing_models:
            raise RuntimeError(
                "Не найдены модельные карточки для учебных цен: "
                + "; ".join(missing_models)
            )
    finally:
        connection.close()

    return {
        "demo_offers_inserted": inserted_offers,
        "demo_price_observations_inserted": inserted_observations,
    }


if __name__ == "__main__":
    seed_database()

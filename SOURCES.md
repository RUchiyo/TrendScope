# Источники данных TrendScope

Документ различает фактические данные, используемые в первой версии, и демонстрационные записи, добавленные только для проверки интерфейса.

## 1. Google Trends — фактический источник поискового интереса

- Сайт: https://trends.google.com/trends/
- Метрика: относительный индекс поискового интереса 0–100.
- Получение в текущей версии: ручная выгрузка CSV пользователем.
- Импортёр: `collectors/google_trends.py`.
- Таблицы базы: `sources` и `popularity_observations`.
- Параметры загруженной выгрузки: регион Россия, все категории, недельная периодичность; поисковые темы Labubu, Pop It и Spinner.
- Период набора: 5 декабря 2021 года — 6 декабря 2026 года; 262 недельных наблюдения на каждую тему, всего 786 записей.
- Файл CSV-выгрузки и SQLite-база в репозиторий не входят: их нужно импортировать вручную по инструкции из README.

### Ограничения

Индекс нормируется в контексте параметров выгрузки и отражает относительную популярность поискового запроса. Значение 100 означает максимум в рамках соответствующего набора, а не 100 запросов или 100 покупок.

Индекс не является количеством продаж, реальным спросом, количеством покупателей или абсолютным числом запросов. Нельзя напрямую сопоставлять разные выгрузки с различающимися регионами, периодами, категориями или наборами запросов. Google Trends не даёт оснований делать вывод о количестве проданных единиц товара.

## 2. Каталог: реальные модели и официальные страницы

Каталог содержит 60 товарных тем. Для каждой темы в `database/seed.py` указана одна реальная модель или продуктовая линейка, бренд, серия, краткое описание и ссылка на официальную страницу производителя. Если у линейки нет отдельной официальной страницы, используется открытая энциклопедическая статья (это явно указано в таблице).

| Товарная тема | Модель / линейка | Бренд | Источник сведений |
|---|---|---|---|
| Labubu | LABUBU The Monsters Plush Pendant | Pop Mart | https://www.popmart.com/us/collection/143/labubu-plush |
| Pop It | Pop It! Fidget Toy | Buffalo Games | https://buffalogames.com/ |
| Spinner | Fidget Spinner | Разные производители | https://en.wikipedia.org/wiki/Fidget_spinner (энциклопедическая статья) |
| Sonny Angel | Sonny Angel Animal Series | Dreams Inc. | https://www.sonnyangel.com/en/products/ |
| Smiski | Smiski Living Series | Dreams Inc. | https://smiski.com/e/products/living/ |
| Sylvanian Families | Sylvanian Families House | Epoch | https://www.sylvanianfamilies.com/en-uk/ |
| Jellycat | Bashful Bunny | Jellycat | https://jellycat.com/collections/bashful-bunnies/ |
| Hot Wheels | Hot Wheels Premium Car Culture | Mattel | https://shop.mattel.com/collections/hot-wheels-premium |
| Matchbox | Matchbox Moving Parts | Mattel | https://shop.mattel.com/collections/matchbox |
| Beyblade X | Beyblade X Starter Pack | Takara Tomy / Hasbro | https://beyblade.com/ |
| Коллекционные роботы | Transformers Generations | Hasbro | https://www.hasbropulse.com/collections/transformers |
| Фэнтезийные драконы | Schleich Eldrador Creatures Dragon | Schleich | https://us.schleich-s.com/collections/eldrador |
| Пиратские миниатюры | Playmobil Pirates | Playmobil | https://www.playmobil.com/en-us/web-shop/pirates/ |
| Коллекционные кошки | Schleich Farm World Cat | Schleich | https://us.schleich-s.com/collections/farm-world |
| Коллекционные собаки | Schleich Farm World Dog | Schleich | https://us.schleich-s.com/collections/farm-world |
| Коллекционные мишки | Steiff Teddy Bear | Steiff | https://www.steiff.com/en/exclusive-world-of-collectors/limited-edition/teddy-bears |
| Фигурки blind box | SKULLPANDA | Pop Mart | https://www.popmart.com/us/collection/2/skullpanda |
| Фигурки супергероев | Funko Pop! Marvel | Funko | https://funko.com/ |
| Gundam | HG 1/144 RX-78-2 Gundam | Bandai | https://gundam-official.com/ |
| Динозавры | Schleich Dinosaurs T-Rex | Schleich | https://us.schleich-s.com/collections/dinosaurs |
| Инопланетные фигурки | Funko Pop! Alien | Funko | https://funko.com/ |
| Фигурки-грибочки | Enid the Neon Yellow Mushroom | Jazwares | https://shop.jazwares.com/products/squishmallows-enid-neon-yellow-mushroom |
| Игрушки-акулы | Mav the Blue Shark Holding Ice Cream | Jazwares | https://shop.jazwares.com/products/squishmallows-mav-the-blue-shark-holding-ice-cream |
| Модели поездов | BRIO World Railway Starter Set | BRIO | https://en.wikipedia.org/wiki/Brio_(company) (энциклопедическая статья) |
| Игрушечные скутеры | Micro Mini Deluxe Scooter | Micro | https://microkickboard.com/ |
| Конструкторы | LEGO Classic | LEGO | https://en.wikipedia.org/wiki/Lego (энциклопедическая статья) |
| Кукольные домики | Playmobil Large Dollhouse | Playmobil | https://www.playmobil.com/en-us/large-dollhouse/70205.html |
| Squishy-пельмени | Dash the Winking White Dumpling | Jazwares | https://shop.jazwares.com/products/squishmallows-8-inch-dash-winking-white-dumpling |
| Гоночные машинки | Hot Wheels Racing Car | Mattel | https://shop.mattel.com/collections/hot-wheels |
| Коллекционные миниатюры | Mini Brands | ZURU | https://zurutoys.com/en-US/brands/mini-brands |
| Molly | MEGA SPACE MOLLY 400% Stitch | Pop Mart | https://www.popmart.com/us/collection/6/molly |
| Dimoo | DIMOO WORLD x DIMOO Series Figures | Pop Mart | https://www.popmart.com/us/collection/10/dimoo |
| Crybaby | CRYBABY x Powerpuff Girls Series Figures | Pop Mart | https://www.popmart.com/us/collection/12/crybaby |
| Hirono | Hirono The Other One Series Figures | Pop Mart | https://www.popmart.com/us/collection/33/hirono |
| Pucky | Pucky Roly-Poly Kitty Series Vinyl Plush Blind Box | Pop Mart | https://www.popmart.com/us/collection/8/pucky |
| Disney Blind Box | Disney Mickey Family Cute Together Keychain Series Figures | Pop Mart | https://www.popmart.com/us/collection/16/disney |
| Tamagotchi | Original Tamagotchi | Bandai | https://tamagotchi-official.com/us/series/original/ |
| Pokemon Plush | Poke Plush (Pokemon Center) | Pokemon | https://www.pokemoncenter.com/category/plush |
| Monopoly | Monopoly Board Game | Hasbro | https://monopoly.hasbro.com/en-us |
| UNO | UNO Card Game | Mattel | https://corporate.mattel.com/brand-portfolio/uno |
| Play-Doh | Play-Doh Modeling Compound | Hasbro | https://playdoh.hasbro.com/en-us |
| Nerf | Nerf N Series Blaster | Hasbro | https://nerf.hasbro.com/en-us |
| My Little Pony | My Little Pony Figure | Hasbro | https://mylittlepony.hasbro.com/en-us |
| Barbie | Barbie Doll | Mattel | https://shop.mattel.com/collections/barbie |
| Fisher-Price Little People | Little People Playset | Fisher-Price | https://www.fisher-price.com/en-us/shop/brands/little-people |
| LEGO City | LEGO City Set | LEGO | https://www.lego.com/en-us/themes/city |
| LEGO Star Wars | LEGO Star Wars Set | LEGO | https://www.lego.com/en-us/themes/star-wars |
| LEGO Technic | LEGO Technic Set | LEGO | https://www.lego.com/en-us/themes/technic |
| Rubik's Cube | Rubik's Cube 3x3 | Spin Master | https://www.rubiks.com/en-us/products/rubiks-cube-3x3 |
| Instax Mini 12 | instax mini 12 Instant Camera | Fujifilm | https://instax.com/mini12/en/ |
| Polaroid Now | Polaroid Now Generation 2 Instant Camera | Polaroid | https://us.polaroid.com/collections/instant-cameras |
| Casio G-SHOCK DW-5600 | G-SHOCK DW-5600UE-1V | Casio | https://www.casio.com/us/watches/gshock/product.DW-5600UE-1V/ |
| Hello Kitty | Hello Kitty Plush | Sanrio | https://www.sanrio.com/collections/hello-kitty |
| Mega Pokemon | Mega Pokemon Building Set | Mega Brands | https://shop.mattel.com/collections/mega |
| Ravensburger Puzzle | Ravensburger Jigsaw Puzzle | Ravensburger | https://www.ravensburger.us/en-US/products/jigsaw-puzzles |
| Squishmallows Original | Squishmallows Original Plush | Squishmallows | https://shop.jazwares.com/pages/squishmallows |
| Funko Bitty Pop! | Bitty Pop! Collectible | Funko | https://funko.com/bitty-pop.html |
| Nanoblock | nanoblock Building Kit | Kawada | https://www.nanoblock.us/ |
| Magic: The Gathering | Magic: The Gathering Booster Pack | Wizards of the Coast | https://magic.wizards.com/en/products |
| Pokemon Trading Card Game | Pokemon TCG Product | Pokemon | https://www.pokemon.com/us/pokemon-tcg |

Названия моделей, серии и ссылки перенесены вручную из официальных каталогов брендов. Цены на этих страницах не фиксировались: они зависят от региона, продавца и даты.

### Цены и предложения продавцов

В комплект поставки не входят предложения продавцов и наблюдения цен: в свежей базе после `python -m database.seed` их ноль. Это сделано намеренно, чтобы не выдавать демонстрационные числа за рыночные.

Цены добавляются вручную по шаблону `data/imports/catalog_template.xlsx` (или `data/imports/catalog_example.csv`) и загружаются командой `python -m collectors.catalog_prices` (`collectors/catalog_prices.py`). В шаблоне строки 2–7 — примеры с вымышленными названиями и адресами `example.com`; перед импортом их нужно удалить. Для каждого наблюдения указываются продавец, вариант, цена, валюта, дата, площадка и ссылка на конкретное предложение. Правила:
- не выдумывать продавцов, цены и ссылки;
- фиксировать цену только с реальной страницы предложения;
- не использовать парсинг маркетплейсов, обход CAPTCHA и прокси;
- хранить дату наблюдения, потому что цена без даты теряет смысл.

Импорт идемпотентен: повторная загрузка того же файла не создаёт дубликаты. При конфликте цен для одного предложения на одну дату изменения откатываются. Строки с адресами `example.com` отклоняются как примеры из шаблона.

### Фактические открытые наблюдения цен (добавлено для рабочей версии)

В репозиторий добавлен файл `data/imports/real_offers_2026-12-15.csv` с подтверждёнными ценами из открытых официальных страниц (наблюдение: 2026-12-15). Это не срез рынка и не данные маркетплейсов.

| Товарная тема | Продавец / площадка | Вариант | Цена | Источник |
|---|---|---|---|---|
| Labubu | Pop Mart US | THE MONSTERS - Exciting Macaron Vinyl Face Blind Box | 26.99 USD | https://www.popmart.com/us/products/675/the-monsters-exciting-macaron-vinyl-face-blind-box |
| Labubu | Pop Mart US | THE MONSTERS - Have a Seat Vinyl Plush Blind Box | 26.99 USD | https://www.popmart.com/us/products/1372/the-monsters-have-a-seat-vinyl-plush-blind-box |
| Labubu | Pop Mart US | THE MONSTERS - I FOUND YOU Vinyl Face Doll | 199.99 USD | https://www.popmart.com/us/products/878/the-monsters-i-found-you-vinyl-face-doll |
| Labubu | Pop Mart US | THE MONSTERS - ANGEL IN CLOUDS Vinyl Face Doll | 299.99 USD | https://www.popmart.com/us/products/1607/the-monsters-angel-in-clouds-vinyl-face-doll |
| Labubu | Pop Mart US | THE MONSTERS Big into Energy Series - Vinyl Plush Pendant Blind Box | 26.99 USD | https://www.popmart.com/us/products/2155/the-monsters-big-into-energy-series-vinyl-plush-pendant-blind-box |
| Instax Mini 12 | instax US (Fujifilm) | Instax Mini 12 camera (MSRP) | 93.95 USD | https://www.instaxus.com/cameras/instax-mini-12/ |

Ограничения:
- «Золотое яблоко» и Avito не включены: Gold Apple отдаёт страницу проверки устройства/антибот, Avito не собирается автоматически; добавлять неподтверждённые предложения нельзя.
- Цена Instax Mini 12 указана как MSRP производителя на официальной странице instax US; цена у ритейлеров может отличаться.
- Цены Pop Mart US указаны в USD на официальных страницах товаров Pop Mart US.

## 3. Иллюстративные графики интереса

Тем же модулем создаётся отдельный набор из 60 условных временных рядов по 262 недельных значения (с 5 декабря 2021 года по 6 декабря 2026 года).

Значения генерируются математическими функциями с разными формами динамики: резкий всплеск, постепенный рост, постепенное снижение, сезонные колебания, циклические колебания и относительно стабильный уровень. Они нужны для визуальной демонстрации возможностей построения графиков и управления периодом.

Эти ряды:
- не являются выгрузками Google Trends;
- не отражают фактическую популярность или продажи;
- не являются рейтингом товаров и не используются для прогнозирования;
- хранятся под отдельными значениями `metric` и `unit`, не смешиваясь с фактическими наблюдениями.

В интерфейсе такой набор помечается как демонстрационный.

## 4. Иллюстрации каталога

В каталоге используются локальные оригинальные векторные иллюстрации, подготовленные для оформления карточек. Они не являются официальными фотографиями товаров, не подтверждают производителя, серию или подлинность продукта и могут быть заменены на фотографии с разрешённым использованием.

## 5. Возможные источники для дальнейшего расширения

Wildberries, Ozon, Avito и Яндекс Wordstat могут рассматриваться как направления дальнейшего развития, но автоматический сбор данных из них в текущей версии не реализован.

Перед интеграцией каждого источника необходимо отдельно проверить доступность официального интерфейса/API, условия использования, права на получение и хранение данных, ограничения частоты запросов и правила распространения результатов. Наличие API для продавца не означает наличие доступа к полному рынку, продажам всех продавцов или данным всех товаров.

Не следует обходить технические ограничения площадок, использовать CAPTCHA-решатели, прокси для обхода блокировок или имитировать действия пользователей. Для учебной версии предпочтительны разрешённый API, ручной экспорт или данные, предоставленные с разрешением.

## 6. Термины и интерпретация

| Показатель | Что отражает | Чего не доказывает |
|---|---|---|
| Google Trends index | Относительный поисковый интерес | Покупки, продажи или абсолютное число запросов |
| Иллюстративная кривая | Пример формы временного ряда | Фактическую популярность, спрос или прогноз |
| Количество предложений | Число записей о предложениях в собранном наборе | Наличие на складе, спрос или число продаж |
| Цена предложения | Наблюдаемую цену в момент фиксации | Фактическую цену завершённой сделки |
| История цен | Изменение зафиксированных значений во времени | Будущую цену |

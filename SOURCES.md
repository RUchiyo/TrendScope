# Источники данных TrendScope

Документ отделяет фактические данные от условных демонстрационных рядов и поясняет, какие выводы можно и нельзя делать по наблюдениям TrendScope.

## 1. Google Trends — фактический источник поискового интереса

- Сайт: https://trends.google.com/trends/
- Метрика: относительный индекс поискового интереса 0–100.
- Получение в текущей версии: ручная выгрузка CSV пользователем.
- Импортёр: `collectors/google_trends.py`.
- Таблицы базы: `sources` и `popularity_observations`.
- Параметры ранее загруженной выгрузки: регион Россия, все категории, недельная периодичность; поисковые темы Labubu, Pop It и Spinner.
- Период набора: 5 декабря 2021 года — 6 декабря 2026 года; 262 недельных наблюдения на каждую тему, всего 786 записей.
- Исходный CSV и SQLite-база не входят в репозиторий. При развёртывании чистой копии эти фактические точки не появятся автоматически — CSV нужно импортировать отдельно по README.

### Ограничения

Индекс нормируется в рамках параметров конкретной выгрузки. Значение 100 означает максимум внутри выбранного набора, а не 100 запросов или 100 покупок. Индекс не показывает абсолютное число запросов, покупателей, покупок или продаж.

Нельзя напрямую сопоставлять выгрузки с различающимися регионами, периодами, категориями или наборами запросов. Google Trends не даёт оснований делать вывод о количестве проданных единиц товара.

## 2. Каталог: 60 товарных тем и 62 модели

Каталог разделён на две группы: небольшие игрушки и коллекционные товары, а также компактная электроника. В нём 60 тематических позиций и 62 модельные карточки: тема Labubu включает три отдельные модели. Такое разделение не смешивает blind box, плюшевую фигурку и брелок в одну позицию.

Крупные игровые наборы, самокаты, большие плюшевые игрушки, дорогие фотоаппараты и часы исключены из первой версии. Для каждой модели в `database/seed.py` указаны бренд, серия, описание и ссылка на официальный сайт производителя, страницу линейки или другой релевантный первичный источник.

| Товарная тема | Модель / линейка | Бренд | Источник сведений |
|---|---|---|---|
| Labubu | THE MONSTERS - Exciting Macaron Vinyl Face Blind Box | Pop Mart | official_urlhttps://www.popmart.com/us/products/675/the-monsters-exciting-macaron-vinyl-face-blind-box |
| Labubu | THE MONSTERS - Have a Seat Vinyl Plush Blind Box | Pop Mart | official_urlhttps://www.popmart.com/us/products/1372/the-monsters-have-a-seat-vinyl-plush-blind-box |
| Labubu | THE MONSTERS Big into Energy Series - Vinyl Plush Pendant Blind Box | Pop Mart | official_urlhttps://www.popmart.com/us/products/2155/the-monsters-big-into-energy-series-vinyl-plush-pendant-blind-box |
| Pop It | Pop It! Fidget Toy | Buffalo Games | official_urlhttps://buffalogames.com/ |
| Spinner | Fidget Spinner | Разные производители | official_urlhttps://en.wikipedia.org/wiki/Fidget_spinner |
| Sonny Angel | Sonny Angel Animal Series | Dreams Inc. | official_urlhttps://www.sonnyangel.com/en/products/ |
| Smiski | Smiski Living Series | Dreams Inc. | official_urlhttps://smiski.com/e/products/living/ |
| REDMI Buds 6 Play | REDMI Buds 6 Play Wireless Earbuds | Xiaomi | official_urlhttps://www.mi.com/global/product/redmi-buds-6-play/ |
| Jellycat Bag Charm | Amuseables Peanut Bag Charm | Jellycat | official_urlhttps://jellycat.com/amuseables-peanut-bag-charm/ |
| Hot Wheels | Hot Wheels Premium Car Culture | Mattel | official_urlhttps://shop.mattel.com/collections/hot-wheels-premium |
| Matchbox | Matchbox Moving Parts | Mattel | official_urlhttps://shop.mattel.com/collections/matchbox |
| Beyblade X | Beyblade X Starter Pack | Takara Tomy / Hasbro | official_urlhttps://beyblade.com/ |
| Коллекционные роботы | Transformers Generations | Hasbro | official_urlhttps://www.hasbropulse.com/collections/transformers |
| Фэнтезийные драконы | Schleich Eldrador Creatures Dragon | Schleich | official_urlhttps://us.schleich-s.com/collections/eldrador |
| Furby Furblets Derpy Tiger | Furby Furblets KPop Demon Hunters Derpy Tiger | Hasbro | official_urlhttps://newsroom.hasbro.com/news-releases/news-release-details/hasbro-unveils-kpop-demon-hunters-toy-line |
| Коллекционные кошки | Schleich Farm World Cat | Schleich | official_urlhttps://us.schleich-s.com/collections/farm-world |
| Коллекционные собаки | Schleich Farm World Dog | Schleich | official_urlhttps://us.schleich-s.com/collections/farm-world |
| Soundcore Select 4 Go | soundcore Select 4 Go Bluetooth Speaker | soundcore (Anker) | official_urlhttps://www.soundcore.com/eu/products/a31x1-select-4-go-bluetooth-speaker?variant=55770466189699 |
| Фигурки blind box | SKULLPANDA | Pop Mart | official_urlhttps://www.popmart.com/us/collection/2/skullpanda |
| Фигурки супергероев | Funko Pop! Marvel | Funko | official_urlhttps://funko.com/ |
| Gundam | HG 1/144 RX-78-2 Gundam | Bandai | official_urlhttps://gundam-official.com/ |
| Динозавры | Schleich Dinosaurs T-Rex | Schleich | official_urlhttps://us.schleich-s.com/collections/dinosaurs |
| Инопланетные фигурки | Funko Pop! Alien | Funko | official_urlhttps://funko.com/ |
| Фигурки-грибочки | Enid the Neon Yellow Mushroom | Jazwares | official_urlhttps://shop.jazwares.com/products/squishmallows-enid-neon-yellow-mushroom |
| Logitech Pebble Mouse 2 | Pebble Mouse 2 M350s Wireless Mouse | Logitech | official_urlhttps://www.logitech.com/en-eu/shop/p/pebble-2-m350s-wireless-mouse.910-007015 |
| Phomemo M02 | Phomemo M02 Inkless Mini Printer | Phomemo | official_urlhttps://phomemo.com/products/m02-portable-printer/ |
| Xiaomi Smart Band 10 | Xiaomi Smart Band 10 | Xiaomi | official_urlhttps://www.mi.com/nl/product/xiaomi-smart-band-10/ |
| Anker Nano Charger | Anker Nano Charger (30W) | Anker | official_urlhttps://www.anker.com/products/a2147 |
| Anker Nano Power Bank | Anker Nano Power Bank (10K, 45W) | Anker | official_urlhttps://www.anker.com/eu-en/products/a1259-built-in-cable-power-bank-10000mah |
| Squishy-пельмени | Dash the Winking White Dumpling | Jazwares | official_urlhttps://shop.jazwares.com/products/squishmallows-8-inch-dash-winking-white-dumpling |
| Гоночные машинки | Hot Wheels Racing Car | Mattel | official_urlhttps://shop.mattel.com/collections/hot-wheels |
| Коллекционные миниатюры | Mini Brands | ZURU | official_urlhttps://zurutoys.com/en-US/brands/mini-brands |
| UGREEN Nexode 30W | UGREEN Nexode 30W USB-C Charger | UGREEN | official_urlhttps://eu.ugreen.com/collections/gan-chargers |
| Dimoo | DIMOO WORLD x DIMOO Series Figures | Pop Mart | official_urlhttps://www.popmart.com/us/collection/10/dimoo |
| Crybaby | CRYBABY x Powerpuff Girls Series Figures | Pop Mart | official_urlhttps://www.popmart.com/us/collection/12/crybaby |
| Hirono | Hirono The Other One Series Figures | Pop Mart | official_urlhttps://www.popmart.com/us/collection/33/hirono |
| Pucky | Pucky Roly-Poly Kitty Series Vinyl Plush Blind Box | Pop Mart | official_urlhttps://www.popmart.com/us/collection/8/pucky |
| Disney Blind Box | Disney Mickey Family Cute Together Keychain Series Figures | Pop Mart | official_urlhttps://www.popmart.com/us/collection/16/disney |
| Tamagotchi | Original Tamagotchi | Bandai | official_urlhttps://tamagotchi-official.com/us/series/original/ |
| Pokémon Sitting Cuties | Pokémon Sitting Cuties Mini Plush | The Pokémon Company | official_urlhttps://www.pokemon.com/uk/pokemon-news/buddy-up-with-sitting-cuties-at-the-pokemon-center |
| Monopoly Deal | Monopoly Deal Card Game | Hasbro | official_urlhttps://instructions.hasbro.com/en-us/instruction/monopoly-deal-card-game-instructions |
| UNO | UNO Card Game | Mattel | official_urlhttps://corporate.mattel.com/brand-portfolio/uno |
| Play-Doh | Play-Doh Modeling Compound | Hasbro | official_urlhttps://playdoh.hasbro.com/en-us |
| Pokémon TCG 30th Celebration | Pokémon TCG: 30th Celebration Booster Bundle | The Pokémon Company | official_urlhttps://www.pokemon.com/us/pokemon-tcg/product-gallery/30th-celebration-booster-bundle |
| My Little Pony | My Little Pony Figure | Hasbro | official_urlhttps://mylittlepony.hasbro.com/en-us |
| Mini BarbieLand | Mini BarbieLand Mini Dolls | Mattel | official_urlhttps://shop.mattel.com/collections/barbie-mini-dolls |
| Fisher-Price Little People | Little People Playset | Fisher-Price | official_urlhttps://www.fisher-price.com/en-us/shop/brands/little-people |
| Teenie NeeDoh | Teenie NeeDoh Sensory Toy | Schylling | official_urlhttps://schylling.com/brand/needoh/ |
| KPop Demon Hunters Cards | KPop Demon Hunters Collectible Trading Cards — Energy Edition Series 2 | KAYOU | official_urlhttps://www.kayouofficial.com/en-US/series/series-41jmupca |
| KPop Demon Hunters Keychains | Hello Friend Mini Collectible Keychain Figures | Mattel | official_urlhttps://www.netflix.com/tudum/articles/kpop-demon-hunters-2026-holiday-gift-guide |
| Rubik's Cube | Rubik's Cube 3x3 | Spin Master | official_urlhttps://www.rubiks.com/en-us/products/rubiks-cube-3x3 |
| NeeDoh Nice Cube | NeeDoh Nice Cube | Schylling | official_urlhttps://schylling.com/product/needoh-nice-cube/ |
| NeeDoh Nice Cube Swirl | NeeDoh Nice Cube Swirl | Schylling | official_urlhttps://schylling.com/product/needoh-nice-cube-swirl/ |
| NeeDoh Nice Ice Baby | NeeDoh Nice Ice Baby | Schylling | official_urlhttps://schylling.com/product/needoh-nice-ice-baby/ |
| Hello Kitty Keychain | Hello Kitty Plush Mascot Keychain | Sanrio | official_urlhttps://www.sanrio.com/collections/keychains |
| Furby Furblets Saja Boy Demon | Furby Furblets KPop Demon Hunters Saja Boy Demon | Hasbro | official_urlhttps://newsroom.hasbro.com/news-releases/news-release-details/hasbro-unveils-kpop-demon-hunters-toy-line |
| Ravensburger Puzzle | Ravensburger Jigsaw Puzzle | Ravensburger | official_urlhttps://www.ravensburger.us/en-US/products/jigsaw-puzzles |
| Squish-a-longs | Squish-a-longs Mini-Squish Collectibles | Jazwares | official_urlhttps://shop.jazwares.com/pages/squishalongs |
| Funko Bitty Pop! | Bitty Pop! Collectible | Funko | official_urlhttps://funko.com/bitty-pop.html |
| Nanoblock | nanoblock Building Kit | Kawada | official_urlhttps://www.nanoblock.us/ |
| Magic: The Gathering | Magic: The Gathering Booster Pack | Wizards of the Coast | official_urlhttps://magic.wizards.com/en/products |
| Pokemon Trading Card Game | Pokemon TCG Product | Pokemon | official_urlhttps://www.pokemon.com/us/pokemon-tcg |

### Дополнительные первичные источники для новых и трендовых позиций

- **NeeDoh / Schylling:** официальные страницы [Nice Cube](https://schylling.com/product/needoh-nice-cube/), [Nice Cube Swirl](https://schylling.com/product/needoh-nice-cube-swirl/), [Nice Ice Baby](https://schylling.com/product/needoh-nice-ice-baby/) и [линейка NeeDoh](https://schylling.com/brand/needoh/). На страницах производителя указаны свойства и форматы этих небольших сенсорных игрушек.
- **Furby Furblets KPop Demon Hunters:** [пресс-релиз Hasbro от 27 января 2026 года](https://newsroom.hasbro.com/news-releases/news-release-details/hasbro-unveils-kpop-demon-hunters-toy-line) описывает миниатюрные Furblets Derpy Tiger и Saja Boy Demon, их звуковые эффекты и клипсы для переноски.
- **KPop Demon Hunters collectible:** [страница KAYOU Energy Edition Series 2](https://www.kayouofficial.com/en-US/series/series-41jmupca) используется для карточек; [страница Mattel Hello Friend Mini Collectible Keychain Figures](https://shop.mattel.com/products/kpop-demon-hunters-hello-friend-mini-collectible-keychain-figures-jrn57) — для мини-брелоков. Контекст актуального выпуска также приведён в [материале Netflix Tudum от ноября 2026 года](https://www.netflix.com/tudum/articles/kpop-demon-hunters-2026-holiday-gift-guide).
- **Pokémon TCG 30th Celebration:** [официальная карточка набора](https://www.pokemon.com/us/pokemon-tcg/product-gallery/30th-celebration-booster-bundle) и [официальное объявление Pokémon](https://www.pokemon.com/us/pokemon-news/celebrate-30-years-of-pokemon-with-pokemon-tcg-30th-celebration) используются для описания юбилейного выпуска.
- **Миниатюрные Squishmallows:** [официальная страница Squish-a-longs от Jazwares](https://shop.jazwares.com/pages/squishalongs) описывает коллекционные фигурки Mini-Squish размером около одного дюйма.
- **Компактные коллекционные аксессуары:** [Jellycat Peanut Bag Charm](https://jellycat.com/amuseables-peanut-bag-charm/), [Sanrio Keychains](https://www.sanrio.com/collections/keychains), [Mini BarbieLand](https://shop.mattel.com/collections/barbie-mini-dolls), [Monopoly Deal](https://instructions.hasbro.com/en-us/instruction/monopoly-deal-card-game-instructions) и [Pokémon Sitting Cuties](https://www.pokemon.com/uk/pokemon-news/buddy-up-with-sitting-cuties-at-the-pokemon-center).

### Компактная электроника

- [REDMI Buds 6 Play](https://www.mi.com/global/product/redmi-buds-6-play/) — TWS-наушники.
- [soundcore Select 4 Go](https://www.soundcore.com/eu/products/a31x1-select-4-go-bluetooth-speaker?variant=55770466189699) — компактная Bluetooth-колонка.
- [Logitech Pebble Mouse 2 M350s](https://www.logitech.com/en-eu/shop/p/pebble-2-m350s-wireless-mouse.910-007015) — небольшая беспроводная мышь.
- [Phomemo M02](https://phomemo.com/products/m02-portable-printer/) — карманный термопринтер.
- [Xiaomi Smart Band 10](https://www.mi.com/nl/product/xiaomi-smart-band-10/) — фитнес-браслет.
- [Anker Nano Charger 30W](https://www.anker.com/products/a2147) — компактное зарядное устройство.
- [Anker Nano Power Bank 10K](https://www.anker.com/eu-en/products/a1259-built-in-cable-power-bank-10000mah) — внешний аккумулятор со встроенным кабелем.
- [UGREEN Nexode 30W](https://eu.ugreen.com/collections/gan-chargers) — компактное GaN-зарядное устройство.

Ссылки на категории производителей иногда ведут на страницу линейки, а не на единственный SKU. Наличие карточки в каталоге не означает, что товар прямо сейчас доступен для покупки в России или у определённого продавца.

## 3. Открытые наблюдения цен, включённые в репозиторий

Файл `data/imports/real_offers_2026-12-15.csv` содержит шесть снимков открытых цен из официальных магазинов США. Дата фиксации в файле — **15 декабря 2026 года**.

| Товарная тема | Модель | Продавец | Цена | Источник |
|---|---|---|---:|---|
| Labubu | THE MONSTERS - Exciting Macaron Vinyl Face Blind Box | Pop Mart US | 26.99 USD | https://www.popmart.com/us/products/675/the-monsters-exciting-macaron-vinyl-face-blind-box |
| Labubu | THE MONSTERS - Have a Seat Vinyl Plush Blind Box | Pop Mart US | 26.99 USD | https://www.popmart.com/us/products/1372/the-monsters-have-a-seat-vinyl-plush-blind-box |
| Labubu | THE MONSTERS Big into Energy Series - Vinyl Plush Pendant Blind Box | Pop Mart US | 26.99 USD | https://www.popmart.com/us/products/2155/the-monsters-big-into-energy-series-vinyl-plush-pendant-blind-box |
| NeeDoh Nice Cube | NeeDoh Nice Cube | Schylling US | 5.99 USD | https://schylling.com/product/needoh-nice-cube/ |
| NeeDoh Nice Cube Swirl | NeeDoh Nice Cube Swirl | Schylling US | 5.99 USD | https://schylling.com/product/needoh-nice-cube-swirl/ |
| NeeDoh Nice Ice Baby | NeeDoh Nice Ice Baby | Schylling US | 1.99 USD | https://schylling.com/product/needoh-nice-ice-baby/ |

Эти строки подтверждают только цену на соответствующей открытой странице и на указанную дату. Это **не** репрезентативный срез рынка, не сравнение продавцов и не данные российских маркетплейсов. Все шесть значений выражены в USD; приложение отображает их как USD, не подменяет рублями и не выполняет конвертацию валют.

При первом запуске эти строки импортируются автоматически только в том случае, если таблица наблюдений цен пуста. Если в базе уже присутствуют пользовательские цены, пример не загружается поверх них.

## 4. Демонстрационные данные

Для 60 товарных тем создаётся отдельный набор из 262 условных недельных значений на тему. В генераторе используются сценарии стабильного уровня, роста, резкого всплеска, снижения, сезонности, цикличности и возвращения интереса.

Эти значения созданы программно для демонстрации интерфейса и работы аналитических функций. Они не являются реальными наблюдениями, рейтингом популярности, прогнозом или подтверждением спроса. В интерфейсе демонстрационный набор явно отделён от Google Trends.

Иллюстрации каталога — оригинальные условные SVG-изображения для оформления карточек; это не официальные фотографии товаров и не фотографии производителей.

## 5. Ограничения сбора и интерпретации данных

- Автоматический сбор предложений с маркетплейсов в текущей версии не реализован.
- CAPTCHA не обходится, прокси и имитация пользовательской активности не используются.
- Цены вводятся вручную или импортируются из подготовленного CSV/XLSX с источником и датой наблюдения.
- Валюты не объединяются в одну статистику и не конвертируются по текущему курсу.
- Количество карточек, предложений и наблюдений не равно спросу, числу продаж или остатку товара.
- Прогноз популярности и прогноз цен не реализованы.

Таким образом, система показывает проверяемые наблюдения и демонстрационные примеры раздельно, не выдавая условные числа за рыночные факты.

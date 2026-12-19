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

Крупные игровые наборы, самокаты, большие плюшевые игрушки, дорогие фотоаппараты и часы исключены из первой версии. Для каждой модели в `database/seed.py` указаны бренд, серия, описание и ссылка на страницу производителя, первичный источник или справочную страницу, если отдельная карточка SKU отсутствует.

| Товарная тема | Модель / линейка | Бренд | Источник сведений |
|---|---|---|---|
| Labubu | THE MONSTERS - Exciting Macaron Vinyl Face Blind Box | Pop Mart | [Страница источника](https://www.popmart.com/us/products/675/the-monsters-exciting-macaron-vinyl-face-blind-box) |
| Labubu | THE MONSTERS - Have a Seat Vinyl Plush Blind Box | Pop Mart | [Страница источника](https://www.popmart.com/us/products/1372/the-monsters-have-a-seat-vinyl-plush-blind-box) |
| Labubu | THE MONSTERS Big into Energy Series - Vinyl Plush Pendant Blind Box | Pop Mart | [Страница источника](https://www.popmart.com/us/products/2155/the-monsters-big-into-energy-series-vinyl-plush-pendant-blind-box) |
| Pop It | Pop It! Fidget Toy | Buffalo Games | [Страница источника](https://buffalogames.com/) |
| Spinner | Fidget Spinner | Разные производители | [Страница источника](https://en.wikipedia.org/wiki/Fidget_spinner) |
| Sonny Angel | Sonny Angel Animal Series | Dreams Inc. | [Страница источника](https://www.sonnyangel.com/en/products/) |
| Smiski | Smiski Living Series | Dreams Inc. | [Страница источника](https://smiski.com/e/products/living/) |
| REDMI Buds 6 Play | REDMI Buds 6 Play Wireless Earbuds | Xiaomi | [Страница источника](https://www.mi.com/global/product/redmi-buds-6-play/) |
| Fuggler Mini Fuggmutts | Fuggler Mini Fuggmutts 5-Inch Keyring | ZURU | [Страница источника](https://zurutoys.com/en-US/products/fuggler-mini-fuggmutts-5-inch-keyring-157134) |
| Hot Wheels | Hot Wheels Premium Car Culture | Mattel | [Страница источника](https://shop.mattel.com/collections/hot-wheels-premium) |
| Matchbox | Matchbox Moving Parts | Mattel | [Страница источника](https://shop.mattel.com/collections/matchbox) |
| Beyblade X | Beyblade X Starter Pack | Takara Tomy / Hasbro | [Страница источника](https://beyblade.com/) |
| Mini Brands Really Works Vinyl | Mini Brands Really Works Vinyl Playset Series 1 | ZURU | [Страница производителя](https://zurutoys.com/en-US/products/mini-brands-really-works-vinyl-playset-series-1-77794) |
| Фэнтезийные драконы | Schleich Eldrador Creatures Dragon | Schleich | [Страница источника](https://us.schleich-s.com/collections/eldrador) |
| Furby Furblets Derpy Tiger | Furby Furblets KPop Demon Hunters Derpy Tiger | Hasbro | [Страница источника](https://newsroom.hasbro.com/news-releases/news-release-details/hasbro-unveils-kpop-demon-hunters-toy-line) |
| Коллекционные кошки | Schleich Farm World Cat | Schleich | [Страница источника](https://us.schleich-s.com/collections/farm-world) |
| Коллекционные собаки | Schleich Farm World Dog | Schleich | [Страница источника](https://us.schleich-s.com/collections/farm-world) |
| Soundcore Select 4 Go | soundcore Select 4 Go Bluetooth Speaker | soundcore (Anker) | [Страница источника](https://www.soundcore.com/eu/products/a31x1-select-4-go-bluetooth-speaker?variant=55770466189699) |
| Фигурки blind box | SKULLPANDA | Pop Mart | [Страница источника](https://www.popmart.com/us/collection/2/skullpanda) |
| Фигурки супергероев | Funko Pop! Marvel | Funko | [Страница источника](https://funko.com/) |
| Gundam | HG 1/144 RX-78-2 Gundam | Bandai | [Страница источника](https://gundam-official.com/) |
| Динозавры | Schleich Dinosaurs T-Rex | Schleich | [Страница источника](https://us.schleich-s.com/collections/dinosaurs) |
| Инопланетные фигурки | Funko Pop! Alien | Funko | [Страница источника](https://funko.com/) |
| Furby Minis | Furby Minis Surprise 2-Pack Series 2 | Hasbro | [Страница источника](https://newsroom.hasbro.com/static-files/bd7a8f8c-7280-468e-b732-1e39efae6f4c#page=14) |
| Logitech Pebble Mouse 2 | Pebble Mouse 2 M350s Wireless Mouse | Logitech | [Страница источника](https://www.logitech.com/en-eu/shop/p/pebble-2-m350s-wireless-mouse.910-007015) |
| Phomemo D30 | Phomemo D30 Portable Bluetooth Home Label Maker | Phomemo | [Страница источника](https://eu.phomemo.com/products/d30-label-maker) |
| Xiaomi Smart Band 10 | Xiaomi Smart Band 10 | Xiaomi | [Страница источника](https://www.mi.com/nl/product/xiaomi-smart-band-10/) |
| Anker Nano Charger | Anker Nano Charger (30W) | Anker | [Страница источника](https://www.anker.com/products/a2147) |
| Xiaomi 22.5W Power Bank | Xiaomi 22.5W Power Bank 10000mAh | Xiaomi | [Страница источника](https://www.mi.com/es/item/3223700668) |
| Squishmallows Clips | 3.5-Inch Pookems the Blue Yeti Clip | Jazwares | [Страница источника](https://shop.jazwares.com/products/squishmallows-pookems-the-blue-yeti-clip) |
| Гоночные машинки | Hot Wheels Racing Car | Mattel | [Страница источника](https://shop.mattel.com/collections/hot-wheels) |
| Коллекционные миниатюры | Mini Brands | ZURU | [Страница источника](https://zurutoys.com/en-US/brands/mini-brands) |
| UGREEN Nexode 30W | UGREEN Nexode 30W USB-C Charger | UGREEN | [Страница источника](https://eu.ugreen.com/collections/gan-chargers) |
| Dimoo | DIMOO WORLD x DIMOO Series Figures | Pop Mart | [Страница источника](https://www.popmart.com/us/collection/10/dimoo) |
| Crybaby | CRYBABY x Powerpuff Girls Series Figures | Pop Mart | [Страница источника](https://www.popmart.com/us/collection/12/crybaby) |
| Hirono | Hirono The Other One Series Figures | Pop Mart | [Страница источника](https://www.popmart.com/us/collection/33/hirono) |
| Pucky | Pucky Roly-Poly Kitty Series Vinyl Plush Blind Box | Pop Mart | [Страница источника](https://www.popmart.com/us/collection/8/pucky) |
| Disney Blind Box | Disney Mickey Family Cute Together Keychain Series Figures | Pop Mart | [Страница источника](https://www.popmart.com/us/collection/16/disney) |
| Tamagotchi | Original Tamagotchi | Bandai | [Страница источника](https://tamagotchi-official.com/us/series/original/) |
| Pokémon Sitting Cuties | Pokémon Sitting Cuties Mini Plush | The Pokémon Company | [Страница источника](https://www.pokemon.com/uk/pokemon-news/buddy-up-with-sitting-cuties-at-the-pokemon-center) |
| Monopoly Deal | Monopoly Deal Card Game | Hasbro | [Страница источника](https://instructions.hasbro.com/en-us/instruction/monopoly-deal-card-game-instructions) |
| UNO | UNO Card Game | Mattel | [Страница источника](https://corporate.mattel.com/brand-portfolio/uno) |
| Play-Doh | Play-Doh Modeling Compound | Hasbro | [Страница источника](https://playdoh.hasbro.com/en-us) |
| 5 Surprise A-Lot-A Axolotls | 5 Surprise A-Lot-A Axolotls Single Capsule | ZURU | [Страница производителя](https://zurutoys.com/en-GB/products/5-surprise-a-lot-a-axolotls-77623) |
| My Little Pony | My Little Pony Figure | Hasbro | [Страница источника](https://mylittlepony.hasbro.com/en-us) |
| Mini BarbieLand | Mini BarbieLand Mini Dolls | Mattel | [Страница источника](https://shop.mattel.com/collections/barbie-mini-dolls) |
| Fisher-Price Little People | Little People Community Single Figure Assortment | Fisher-Price | [Страница источника](https://m.service.mattel.com/us/Technical/productDetail?prodno=JRK10&siteid=27) |
| Teenie NeeDoh | Teenie NeeDoh Sensory Toy | Schylling | [Страница источника](https://schylling.com/brand/needoh/) |
| KPop Demon Hunters Cards | KPop Demon Hunters Collectible Trading Cards — Energy Edition Series 2 | KAYOU | [Страница источника](https://www.kayouofficial.com/en-US/series/series-41jmupca) |
| KPop Demon Hunters Keychains | Hello Friend Mini Collectible Keychain Figures | Mattel | [Страница источника](https://shop.mattel.com/products/kpop-demon-hunters-hello-friend-mini-collectible-keychain-figures-jrn57) |
| Rubik's Cube | Rubik's Cube 3x3 | Spin Master | [Страница источника](https://www.rubiks.com/en-us/products/rubiks-cube-3x3) |
| NeeDoh Nice Cube | NeeDoh Nice Cube | Schylling | [Страница источника](https://schylling.com/product/needoh-nice-cube/) |
| NeeDoh Nice Cube Swirl | NeeDoh Nice Cube Swirl | Schylling | [Страница источника](https://schylling.com/product/needoh-nice-cube-swirl/) |
| NeeDoh Nice Ice Baby | NeeDoh Nice Ice Baby | Schylling | [Страница источника](https://schylling.com/product/needoh-nice-ice-baby/) |
| Hello Kitty Keychain | Hello Kitty Plush Mascot Keychain | Sanrio | [Страница источника](https://www.sanrio.com/collections/keychains) |
| Furby Furblets Saja Boy Demon | Furby Furblets KPop Demon Hunters Saja Boy Demon | Hasbro | [Страница источника](https://newsroom.hasbro.com/news-releases/news-release-details/hasbro-unveils-kpop-demon-hunters-toy-line) |
| Clickeez | Clickeez Series 3 Bubble Pops Collectible Fidget Keycap | Goliath | [Страница источника](https://clickeez.net/) |
| Squish-a-longs | Squish-a-longs Mini-Squish Collectibles | Jazwares | [Страница источника](https://shop.jazwares.com/pages/squishalongs) |
| Funko Bitty Pop! | Bitty Pop! Collectible | Funko | [Страница источника](https://funko.com/bitty-pop.html) |
| Nanoblock | nanoblock Building Kit | Kawada | [Страница источника](https://www.nanoblock.us/) |
| Magic: The Gathering | Magic: The Gathering Booster Pack | Wizards of the Coast | [Страница источника](https://magic.wizards.com/en/products) |
| Pokémon TCG Booster Pack | Pokémon TCG: 30th Celebration Booster Pack | The Pokémon Company | [Объявление о выпуске](https://press.pokemon.com/en/MEDIA-ALERT-Pokemon-Trading-Card-Game-30th-Celebration-Expansion-Launc) |

### Дополнительные первичные источники для новых и трендовых позиций

- **NeeDoh / Schylling:** официальные страницы [Nice Cube](https://schylling.com/product/needoh-nice-cube/), [Nice Cube Swirl](https://schylling.com/product/needoh-nice-cube-swirl/), [Nice Ice Baby](https://schylling.com/product/needoh-nice-ice-baby/) и [линейка NeeDoh](https://schylling.com/brand/needoh/). На страницах производителя указаны свойства и форматы этих небольших сенсорных игрушек.
- **Furby Furblets KPop Demon Hunters:** [пресс-релиз Hasbro от 27 января 2026 года](https://newsroom.hasbro.com/news-releases/news-release-details/hasbro-unveils-kpop-demon-hunters-toy-line) описывает миниатюрные Furblets Derpy Tiger и Saja Boy Demon, их звуковые эффекты и клипсы для переноски.
- **KPop Demon Hunters collectible:** [страница KAYOU Energy Edition Series 2](https://www.kayouofficial.com/en-US/series/series-41jmupca) используется для карточек; [страница Mattel Hello Friend Mini Collectible Keychain Figures](https://shop.mattel.com/products/kpop-demon-hunters-hello-friend-mini-collectible-keychain-figures-jrn57) — для мини-брелоков. Контекст актуального выпуска приведён в [материале Netflix Tudum о товарах по франшизе](https://www.netflix.com/tudum/articles/kpop-demon-hunters-2026-holiday-gift-guide?inapp=true).
- **Pokémon TCG 30th Celebration:** для каталога выбрана отдельная упаковка бустера, а не дорогой крупный комплект. [Официальное объявление Pokémon](https://press.pokemon.com/en/MEDIA-ALERT-Pokemon-Trading-Card-Game-30th-Celebration-Expansion-Launc) описывает юбилейное расширение и коллекционные варианты редкой карты Пикачу.
- **Миниатюрные Squishmallows:** [официальная страница Squish-a-longs от Jazwares](https://shop.jazwares.com/pages/squishalongs) описывает коллекционные фигурки Mini-Squish размером около одного дюйма.
- **Furby Minis Series 2:** [официальный Lookbook Hasbro 2026, стр. 14](https://newsroom.hasbro.com/static-files/bd7a8f8c-7280-468e-b732-1e39efae6f4c#page=14) указывает формат blind bag из двух фигурок размером 1 дюйм, 24 персонажа в серии и рекомендованную цену $3.99 за пару.

- **Mini Brands Really Works Vinyl:** [официальная страница ZURU](https://zurutoys.com/en-US/products/mini-brands-really-works-vinyl-playset-series-1-77794) описывает миниатюрный работающий проигрыватель; указаны габариты 13,2 × 9,2 × 14,1 см и вес 320 г.
- **5 Surprise A-Lot-A Axolotls:** [официальная карточка ZURU](https://zurutoys.com/en-GB/products/5-surprise-a-lot-a-axolotls-77623) указывает одну коллекционную фигурку-аксолотля в капсуле размером 9,5 × 9,5 × 9,5 см и весом около 155 г.
- **Тренды рынка 2026:** [Circana, отчёт за январь–сентябрь 2026 года](https://www.circana.com/post/led-by-collectibles-fandoms-and-adult-consumers-u-s-toy-market-sales-are-up-20-circana-reports) отмечает рост коллекционных игрушек и сенсорных squishy-товаров; [список DreamToys 2026](https://www.toyretailersassociation.co.uk/dreamtoys-2026/) включает компактные товары Clickeez, Mini Brands Really Works Vinyl, NeeDoh и Beyblade. Это ориентир для подбора категорий, а не доказательство спроса на каждую отдельную модель.
- **Fuggler Mini Fuggmutts:** [страница ZURU](https://zurutoys.com/en-US/products/fuggler-mini-fuggmutts-5-inch-keyring-157134) описывает плюшевый брелок 5 дюймов (около 12 см) и семь коллекционных разновидностей.
- **Clickeez / Goliath:** [официальный сайт Clickeez](https://clickeez.net/) описывает карманные коллекционные кейкапы на механических переключателях, которые соединяются друг с другом и носятся как брелоки; третья серия Bubble Pops включает более 70 персонажей.
- **Fisher-Price Little People:** [карточка Community Single Figure Assortment (JRK10)](https://m.service.mattel.com/us/Technical/productDetail?prodno=JRK10&siteid=27) — отдельные небольшие фигурки вместо крупных игровых наборов.
- **Phomemo D30:** [страница производителя](https://eu.phomemo.com/products/d30-label-maker) указывает компактный корпус 131,5 × 75 × 29 мм и вес около 153 г.
- **Squishmallows Clips:** [страница Pookems the Blue Yeti Clip](https://shop.jazwares.com/products/squishmallows-pookems-the-blue-yeti-clip) подтверждает формат плюшевой подвески размером 3,5 дюйма.
- **Компактные коллекционные аксессуары:** [Fuggler Mini Fuggmutts 5-Inch Keyring](https://zurutoys.com/en-US/products/fuggler-mini-fuggmutts-5-inch-keyring-157134), [Sanrio Keychains](https://www.sanrio.com/collections/keychains), [Mini BarbieLand](https://shop.mattel.com/collections/barbie-mini-dolls), [Monopoly Deal](https://instructions.hasbro.com/en-us/instruction/monopoly-deal-card-game-instructions) и [Pokémon Sitting Cuties](https://www.pokemon.com/uk/pokemon-news/buddy-up-with-sitting-cuties-at-the-pokemon-center).

### Компактная электроника

- [REDMI Buds 6 Play](https://www.mi.com/global/product/redmi-buds-6-play/) — TWS-наушники.
- [soundcore Select 4 Go](https://www.soundcore.com/eu/products/a31x1-select-4-go-bluetooth-speaker?variant=55770466189699) — компактная Bluetooth-колонка.
- [Logitech Pebble Mouse 2 M350s](https://www.logitech.com/en-eu/shop/p/pebble-2-m350s-wireless-mouse.910-007015) — небольшая беспроводная мышь.
- [Phomemo D30](https://eu.phomemo.com/products/d30-label-maker) — компактный Bluetooth-принтер этикеток.
- [Xiaomi Smart Band 10](https://www.mi.com/nl/product/xiaomi-smart-band-10/) — фитнес-браслет.
- [Anker Nano Charger 30W](https://www.anker.com/products/a2147) — компактное зарядное устройство.
- [Xiaomi 22.5W Power Bank 10K](https://www.mi.com/es/item/3223700668) — внешний аккумулятор со встроенным кабелем.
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


## Дополнительные фотографии товаров

В карточках части моделей используются фотографии, загружаемые с публичных страниц магазинов и производителей. Ссылка на источник фотографии отображается непосредственно под изображением в приложении. Если фотография для товарной темы не добавлена или внешний источник недоступен, показывается локальная SVG-иллюстрация с пометкой, что это не фотография.

## Снимок цен российских магазинов и площадок — 19 декабря 2026 года

Все значения ниже сохранены как отдельные наблюдения с валютой RUB и ссылкой на страницу, где была найдена цена. Это датированный снимок, не гарантия наличия и не автоматическое обновление цен.

| Модель | Продавец / площадка | Вариант | Цена | Ссылка |
|---|---|---|---:|---|
| Logitech Pebble Mouse 2 M350s | Комус | Чёрный 910-007015 | 2 326 ₽ | https://www.komus.ru/katalog/tekhnika/kompyutery-i-periferiya/periferijnye-ustrojstva/myshi/myshi-besprovodnye/mysh-besprovodnaya-logitech-pebble-mouse-2-m350s-chernaya-910-007015-/p/2058717/ |
| Logitech Pebble Mouse 2 M350s | DNS | Белый 910-007013 | 2 499 ₽ | https://www.dns-shop.ru/product/265f22f5faf3d9cb/mys-besprovodnaa-logitech-pebble-2-m350s-910-007013-belyj/ |
| Xiaomi Smart Band 10 | DNS | Чёрный | 3 199 ₽ | https://www.dns-shop.ru/product/8abbee5c2a35d0a4/fitnes-braslet-xiaomi-smart-band-10/ |
| Soundcore Select 4 Go | Яндекс Маркет, Anker официальный авторизованный магазин | Чёрный A31X1011 | 2 018 ₽ | https://market.yandex.ru/category/anker-soundcore-select-kolonka |
| Soundcore Select 4 Go | Яндекс Маркет, Anker официальный авторизованный магазин | Синий A31X1031 | 2 015 ₽ | https://market.yandex.ru/category/anker-soundcore-select-kolonka |
| REDMI Buds 6 Play | Wildberries, авторизованный партнёр Нова | Чёрный BHR8776GL | 1 390 ₽ | https://www.wildberries.ru/catalog/264068296/detail.aspx |
| REDMI Buds 6 Play | Quke | Чёрный | 3 190 ₽ | https://quke.ru/shop/naushniki-i-audiotehnika/besprovodnye-naushniki/redmi/model-redmi-buds-6-play |
| REDMI Buds 6 Play | Quke | Голубой | 3 190 ₽ | https://quke.ru/shop/naushniki-i-audiotehnika/besprovodnye-naushniki/redmi/model-redmi-buds-6-play |
| NeeDoh Nice Cube | Wildberries, продавец Favorite | Фиолетовый | 364 ₽ | https://www.wildberries.ru/catalog/1098050438/detail.aspx |
| Hot Wheels Premium Car Culture | Wildberries, продавец «Находки из Китая» | Jaguar VR1 1:64 | 982 ₽ | https://www.wildberries.ru/catalog/2410825149/detail.aspx |
| Mini Brands Really Works Vinyl Playset Series 1 | Детский мир | Series 1 | 3 999 ₽ | https://www.detmir.ru/product/index/id/7160811/ |
| Tamagotchi Original | Золотое Яблоко | Gen 1 | 2 299 ₽ | https://goldapple.ru/99000178299-tamagotchi-gen-1 |
| 5 Surprise A-Lot-A Axolotls | Ozon (продавец на странице не указан) | Single Capsule | 1 318 ₽ | https://www.ozon.ru/product/zuru-5-surprise-mini-aksolotl-igrovoy-nabor-shar-syurpriz-a-lot-a-axolotls-igrushki-dlya-1776150222/ |
| Mini BarbieLand Mini Doll House | Детский мир | Mini Doll House HYF44/HYF45 | 1 299 ₽ | https://www.detmir.ru/product/index/id/6661669/ |
| UNO Card Game | Ozon (продавец на странице не указан) | Listing 1441855063 | 614 ₽ | https://www.ozon.ru/product/nastolnaya-igra-uno-mattel-kartochnaya-igra-uno-s-pravilami-na-russkom-yazyke-1441855063/ |
| My Little Pony Figure | Детский мир | Secret Rings F1289EU2 | 149 ₽ | https://www.detmir.ru/product/index/id/3491206/ |
| Anker Nano Charger (30W) | Techonya | White A2147 | 2 190 ₽ | https://techonya.ru/catalog/setevye_zu/23289/ |
| REDMI Buds 6 Play | Ситилинк через Яндекс Маркет | Чёрный BHR8776GL | 1 249 ₽ | https://market.yandex.ru/card/naushniki-xiaomi-redmi-redmi-buds-6-play-bluetooth-vnutrikanalnyye-chernyy-bhr8776gl/103582708630 |
| Xiaomi 22.5W Power Bank 10000mAh | DNS | Бежевый GL | 2 199 ₽ | https://www.dns-shop.ru/product/e135ee5f6117d0a4/portativnyj-akkumulyator-xiaomi-gl-bezevyj/ |



### Ограничения снимка

- Цена зависит от региона, скидок, программы лояльности и продавца на маркетплейсе.
- Несколько карточек на одной площадке не означают независимые рыночные наблюдения.
- Предложения не покрывают весь каталог из 62 моделей: на дату снимка подтверждённые цены есть только у части ассортимента.
- Значения не конвертируются между валютами и не используются как прогноз.
- Автоматический сбор с маркетплейсов не включён; повторное обновление выполняется контролируемым ручным импортом.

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
| Soundcore Select 4 Go | Яндекс Маркет, Anker официальный авторизованный магазин | Чёрный A31X1011 | 3 109 ₽ | https://market.yandex.ru/card/portativnaya-akustika-anker-soundcore-select-4-go-a31x1011-chernyy/4447024656 |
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
- Предложения не покрывают весь каталог из 77 моделей: на дату снимка подтверждённые цены есть только у части ассортимента.
- Значения не конвертируются между валютами и не используются как прогноз.
- Автоматический сбор с маркетплейсов не включён; повторное обновление выполняется контролируемым ручным импортом.


## Дополнительный снимок цен трендовых игрушек — 19 декабря 2026 года

Эти 20 новых записей добавлены в `data/imports/real_offers_2026-12-19.csv`. Все суммы — цены, показанные в открытых карточках Wildberries на дату сбора, а не средняя цена рынка. Часть карточек не раскрывает продавца; в таких случаях это прямо указано. Число оценок приведено только там, где оно было показано в карточке или поисковом результате.

| Модель / карточка | Цена | Продавец / примечание | Оценки | Источник |
|---|---:|---|---:|---|
| Mystery Dumpling Squish Toy | 179 ₽ | ЛИНЗЛАБ | 15 161 | https://www.wildberries.ru/catalog/1388877628/detail.aspx |
| Glowing Dumpling Squish with Orbeez | 357 ₽ | Techwhite | 3 633 | https://www.wildberries.ru/catalog/1192629112/detail.aspx |
| Dumpling Squish Anti-Stress Toy | 288 ₽ | Продавец не указан | 8 | https://www.wildberries.ru/catalog/1281922300/detail.aspx |
| Dumpling Squish with Orbeez | 240 ₽ | Продавец не указан | 128 | https://www.wildberries.ru/catalog/1261942235/detail.aspx |
| Mystery Dumpling Squish Set | 1 388 ₽ | Продавец не указан | Нет оценок | https://www.wildberries.ru/catalog/2024783256/detail.aspx |
| Mystery Dumpling Squish Set | 1 537 ₽ | Продавец не указан | Нет оценок | https://www.wildberries.ru/catalog/2239796551/detail.aspx |
| Wakuku Plush Keychain | 615 ₽ | Продавец не указан | 1 664 | https://www.wildberries.ru/catalog/583226311/detail.aspx |
| Wakuku Four-Figure Keychain Set | 503 ₽ | Topoffy | Нет оценок | https://www.wildberries.ru/catalog/492928926/detail.aspx |
| Wakuku Mystery Figure Box (6 pcs) | 1 494 ₽ | ИП Гасанова М. Д. | 612 | https://www.wildberries.ru/catalog/505142779/detail.aspx |
| Furby Furblets Interactive Toy | 845 ₽ | Продавец не указан | Нет оценок | https://www.wildberries.ru/catalog/1506241748/detail.aspx |
| Furby Furblets Interactive Toy (G1612) | 1 516 ₽ | Продавец не указан | 53 | https://www.wildberries.ru/catalog/1011380772/detail.aspx |
| Furby Furblets Interactive Toy (G1782) | 1 865 ₽ | Продавец не указан | 52 | https://www.wildberries.ru/catalog/1010550963/detail.aspx |
| Funko Pocket POP! KPop Demon Hunters Jinu Keychain | 1 040 ₽ | Империя Игр | Нет оценок | https://www.wildberries.ru/catalog/1102174429/detail.aspx |
| KPop Demon Hunters Mini Figure | 458 ₽ | Лучшие хиты; лицензия не подтверждена | Нет оценок | https://www.wildberries.ru/catalog/645323031/detail.aspx |
| Six Seven 67 Squishy Toy | 315 ₽ | Продавец не указан | Нет оценок | https://www.wildberries.ru/catalog/2360040153/detail.aspx |
| Six Seven 67 Squishy Toy | 565 ₽ | Продавец не указан | Нет оценок | https://www.wildberries.ru/catalog/2019130384/detail.aspx |
| Six Seven 67 Squishy Toy | 361 ₽ | Продавец не указан | Нет оценок | https://www.wildberries.ru/catalog/2358308590/detail.aspx |
| Stitch Plush Keychain | 920 ₽ | Тренд Игрушки; лицензия не подтверждена | Нет оценок | https://www.wildberries.ru/catalog/502004045/detail.aspx |
| Winx Stella 29 cm Doll | 2 106 ₽ | Продавец не указан | 1 357 | https://www.wildberries.ru/catalog/179397248/detail.aspx |
| Winx Bloom 29 cm Doll | 2 201 ₽ | Продавец не указан | Нет оценок | https://www.wildberries.ru/catalog/1933539512/detail.aspx |

## Публичные индикаторы популярности и спроса

Это опубликованные показатели за определённые периоды. Они не являются новыми значениями Google Trends, не все относятся к одному интервалу времени и поэтому не должны объединяться в общий рейтинг без нормализации.

| Товарная тема | Метрика | Значение | Период / пояснение | Источник |
|---|---|---:|---|---|
| Антистресс-пельмень | Запрос «сквиш пельмень» в Wordstat | ≈60 000 запросов/месяц | Россия, 14.06–13.07.2026 | https://seller.ozon.ru/media/trends/trend-na-antistress-pelmeni/ |
| Антистресс-пельмень | Запрос «пельмень антистресс» в Wordstat | ≈37 000 запросов/месяц | Россия, 14.06–13.07.2026 | https://seller.ozon.ru/media/trends/trend-na-antistress-pelmeni/ |
| Антистресс-пельмень | Пользователи Ozon, искавшие похожие товары | >30 000 пользователей/неделю | 08.07–15.07.2026 | https://seller.ozon.ru/media/trends/trend-na-antistress-pelmeni/ |
| Антистресс-пельмень | Средняя цена на Ozon по запросу | 296,6 ₽ | Агрегат Ozon, не отдельное предложение | https://seller.ozon.ru/media/trends/trend-na-antistress-pelmeni/ |
| Антистресс-пельмень | Рост конверсии добавления в корзину на Ozon | +33,3% | Опубликованный показатель площадки; не рост продаж | https://seller.ozon.ru/media/trends/trend-na-antistress-pelmeni/ |
| Антистресс-пельмень | Оборот на Wildberries | ×10 | Апрель 2026 к марту 2026 | https://www.rbc.ru/life/news/6b23e828fbc8212445d5cd6d |
| Антистресс-пельмень | Количество проданных на Wildberries | ×12 | Май 2026 к апрелю 2026 | https://www.rbc.ru/life/news/6b23e828fbc8212445d5cd6d |
| Фигурки blind box | Продажи в натуральном выражении на Wildberries | +73% | Показатель в обзоре рынка 2026 года; период сравнения надо трактовать согласно материалу | https://www.rbc.ru/life/news/6b23e828fbc8212445d5cd6d |
| Winx | Продажи на Avito | ×4 | Лето 2026 к прошлому лету | https://www.rbc.ru/life/news/6b23e828fbc8212445d5cd6d |
| Monster High | Продажи на Avito | ×3,5 | Лето 2026 к прошлому лету | https://www.rbc.ru/life/news/6b23e828fbc8212445d5cd6d |
| Barbie | Продажи на Avito | ×3 | Лето 2026 к прошлому лету | https://www.rbc.ru/life/news/6b23e828fbc8212445d5cd6d |
| Фигурки Twilight | Продажи на Avito | ×8 | Январь–август 2026, опубликованный показатель | https://www.rbc.ru/life/news/6b23e828fbc8212445d5cd6d |

Источники: [публикация Ozon о сквишах-пельменях и Wordstat](https://seller.ozon.ru/media/trends/trend-na-antistress-pelmeni/) и [обзор рыночных трендов игрушек за 2026 год на РБК](https://www.rbc.ru/life/news/6b23e828fbc8212445d5cd6d). Значения оборота, продаж, поисковых запросов и конверсии — разные метрики с разными единицами измерения; их нельзя представлять как одно и то же.

**Важно про Google Trends:** свежая CSV-выгрузка Google Trends в этот снимок не добавлялась. Исторический импортёр Google Trends остаётся отдельным, а новые публичные показатели отображаются как самостоятельные рыночные индикаторы. Индекс 0–100 для этих источников не синтезировался.

## Источники фотографий товаров

- **SKULLPANDA Image of Reality** — карточка товара и изображение фигурки: [CDEK.Shopping](https://cdek.shopping/p/24745896/figurka-pop-mart-skullpanda-image-of-reality-series-the-onlooker). Резервное изображение из карточки продавца SPW: [Yahoo! Shopping](https://store.shopping.yahoo.co.jp/speedwagon/10014168.html). Дата проверки ссылок: 19.12.2026.


## 6. Еженедельное обновление и автоматический импорт

Новые CSV-снимки помещаются в `data/imports/weekly/`:

- `google_trends_YYYY-MM-DD.csv` — выгрузка Google Trends с регионом Россия и категорией «Все категории»;
- `prices_YYYY-MM-DD.csv` — проверенные ценовые наблюдения по формату каталога.

При следующем запуске TrendScope импортирует эти файлы в SQLite. Повторные совпадающие записи пропускаются; конфликты данных приводят к ошибке, а не к молчаливой перезаписи. Публикация нового CSV в ветку `main` запускает обновление Streamlit Cloud.

Получение исходных данных пока не выполняется без участия пользователя. Официальный Google Trends API находится в ограниченном alpha-доступе: [документация Google Trends API](https://developers.google.com/search/apis/trends). Поэтому в проекте используется ручной CSV-экспорт, который затем автоматически загружается в базу. Сбор данных маркетплейсов без официального открытого API не выполняется; CAPTCHA и ограничения площадок не обходятся.



## Wikimedia Pageviews — автоматический публичный сигнал

- Документация API: https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/
- Endpoint: `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/`
- Проект: `en.wikipedia.org`; агент: `user`; частота: дневная.
- Сбор запускается workflow `.github/workflows/weekly_data.yml` по понедельникам в 04:23 UTC.
- В каталог попадают страницы тем и брендов; если точной страницы модели нет, используется контекстная категория/семейство. Конкретный охват описан в поле `description` каждого источника.
- Просмотры страниц не являются поисковыми запросами, продажами, покупателями или складскими остатками. Отсутствие наблюдений не заменяется нулями.

## Ограничения автоматизации

- Цены Wildberries/Ozon/Avito не выгружаются автоматически в обход авторизации, ограничений или условий площадок. Для автоматического сбора цен нужен официальный API с подходящими правами либо отдельный разрешённый поставщик данных.
- Google Trends сейчас загружается из CSV. В проекте не используется неофициальная автоматизация браузера или обход ограниченного доступа к alpha API.
- Учебные цены и синтетические линии интереса служат только для демонстрации и маркируются в базе и интерфейсе.

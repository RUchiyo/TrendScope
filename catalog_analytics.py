"""Приоритет показа популярных моделей каталога TrendScope."""

# Очерёдность основана на наличии опубликованных сигналов и фактических
# рядов интереса. Это редакционный порядок, а не вычисленный рейтинг продаж.
POPULAR_ITEM_ORDER = (
    "Labubu",
    "Фигурки blind box",
    "Антистресс-пельмень",
    "Winx",
    "Pop It",
    "Spinner",
    "Furby Furblets",
    "Wakuku",
    "KPop Demon Hunters",
    "Six Seven 67",
    "Stitch",
    "NeeDoh Nice Cube",
    "Hot Wheels",
)

# Для этих моделей допустим показ только контекстной статистики бренда,
# с явной подписью, что показатель не относится к конкретному SKU.
POPULARITY_CONTEXT_ITEMS = {
}

# Дополнительные брендовые контексты добавляются только при наличии
# отдельного обоснованного сигнала; сейчас карточки используют свои темы.
POPULARITY_CONTEXT_ITEMS = {}



def sort_products_by_popularity(products):
    """Сначала выводит товары с подтверждёнными публичными сигналами.

    Внутри одной темы модели с большим количеством предложений идут выше.
    Для остальных используется число предложений и алфавитный порядок.
    """
    ranks = {name: index for index, name in enumerate(POPULAR_ITEM_ORDER)}
    return sorted(
        products,
        key=lambda product: (
            ranks.get(product.get("item_name"), len(ranks)),
            -int(product.get("offers_count") or 0),
            str(product.get("product_name") or "").casefold(),
        ),
    )

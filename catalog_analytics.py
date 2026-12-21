"""Приоритет показа популярных моделей каталога TrendScope."""

# В начале каталога находятся темы, для которых в приложении могут быть
# доступны фактические ряды Google Trends или Wikimedia Pageviews. Это
# технический приоритет показа, а не рейтинг продаж или спроса.
POPULAR_ITEM_ORDER = (
    "Labubu",
    "Hot Wheels",
    "Tamagotchi",
)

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

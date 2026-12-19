"""Проверка и фильтрация поисковых запросов каталога TrendScope."""

from collections.abc import Iterable, Mapping
from typing import Any


def filter_catalog_products(
    products: Iterable[Mapping[str, Any]],
    *,
    query: str = "",
    selected_series: str = "Все серии",
    selected_category: str = "Все категории",
    only_with_offers: bool = False,
) -> list[Mapping[str, Any]]:
    """Фильтрует модели по словам из запроса, серии, категории и наличию цены.

    Поиск нечувствителен к регистру и учитывает каждое слово запроса во всех
    пользовательски значимых полях карточки: тема, модель, бренд, серия,
    категория и описание.
    """
    normalized_query = " ".join(query.casefold().split())
    terms = normalized_query.split()
    result = []

    for product in products:
        searchable_text = " ".join(
            str(product.get(field) or "")
            for field in (
                "item_name",
                "product_name",
                "brand",
                "series",
                "description",
                "category",
            )
        ).casefold()

        if terms and not all(term in searchable_text for term in terms):
            continue
        if selected_series != "Все серии" and product.get("series") != selected_series:
            continue
        if selected_category != "Все категории" and product.get("category") != selected_category:
            continue
        if only_with_offers and int(product.get("offers_count") or 0) <= 0:
            continue
        result.append(product)

    return result

"""Демонстрационная подборка из десяти моделей и условные ряды для интерфейса.

Значения в product_demo_observations генерируются детерминированно. Они
предназначены только для демонстрации графиков и не являются рыночными
ценами, предложениями, измерениями спроса или прогнозами.
"""
from datetime import date, timedelta
from math import cos, sin

from database.db import get_connection, initialize_database


SHOWCASE_PRODUCTS = (
    {
        "item": "Labubu",
        "name": "THE MONSTERS - Exciting Macaron Vinyl Face Blind Box",
        "base_price": 2690,
        "interest_base": 74,
        "phase": 0.2,
        "wikipedia_title": "Labubu",
    },
    {
        "item": "REDMI Buds 6 Play",
        "name": "REDMI Buds 6 Play Wireless Earbuds",
        "base_price": 1390,
        "interest_base": 58,
        "phase": 0.8,
        "wikipedia_title": None,
    },
    {
        "item": "Soundcore Select 4 Go",
        "name": "soundcore Select 4 Go Bluetooth Speaker",
        "base_price": 3109,
        "interest_base": 43,
        "phase": 1.4,
        "wikipedia_title": None,
    },
    {
        "item": "Logitech Pebble Mouse 2",
        "name": "Pebble Mouse 2 M350s Wireless Mouse",
        "base_price": 2326,
        "interest_base": 49,
        "phase": 2.0,
        "wikipedia_title": None,
    },
    {
        "item": "Xiaomi Smart Band 10",
        "name": "Xiaomi Smart Band 10",
        "base_price": 3199,
        "interest_base": 62,
        "phase": 2.6,
        "wikipedia_title": None,
    },
    {
        "item": "NeeDoh Nice Cube",
        "name": "NeeDoh Nice Cube",
        "base_price": 599,
        "interest_base": 67,
        "phase": 3.1,
        "wikipedia_title": None,
    },
    {
        "item": "Hot Wheels",
        "name": "Hot Wheels Premium Car Culture",
        "base_price": 982,
        "interest_base": 55,
        "phase": 3.7,
        "wikipedia_title": "Hot Wheels",
    },
    {
        "item": "Mini Brands Really Works Vinyl",
        "name": "Mini Brands Really Works Vinyl Playset Series 1",
        "base_price": 3999,
        "interest_base": 47,
        "phase": 4.2,
        "wikipedia_title": None,
    },
    {
        "item": "Tamagotchi",
        "name": "Original Tamagotchi",
        "base_price": 2299,
        "interest_base": 61,
        "phase": 4.8,
        "wikipedia_title": "Tamagotchi",
    },
    {
        "item": "Anker Nano Charger",
        "name": "Anker Nano Charger (30W)",
        "base_price": 2190,
        "interest_base": 39,
        "phase": 5.4,
        "wikipedia_title": None,
    },
)

SHOWCASE_ITEM_NAMES = tuple(sorted({row["item"] for row in SHOWCASE_PRODUCTS}))
SHOWCASE_PRODUCT_NAMES = tuple(row["name"] for row in SHOWCASE_PRODUCTS)
DEMO_METRIC_LABELS = {
    "demo_price": "Условная цена",
    "demo_interest": "Условный индекс интереса",
    "demo_offers": "Условное количество предложений",
}
DEMO_START_DATE = date(2026, 6, 22)
DEMO_WEEKS = 26


def _demo_values(spec, week_index):
    """Формирует воспроизводимые учебные значения, не выдавая их за замеры."""
    phase = spec["phase"]
    price_wave = 0.035 * sin(week_index * 0.58 + phase)
    price_cycle = 0.018 * cos(week_index * 0.23 + phase * 1.7)
    gradual_change = 0.0007 * (week_index - (DEMO_WEEKS - 1) / 2)
    price = round(spec["base_price"] * (1 + price_wave + price_cycle + gradual_change))

    interest = (
        spec["interest_base"]
        + 13 * sin(week_index * 0.39 + phase)
        + 6 * cos(week_index * 0.17 + phase * 1.3)
    )
    interest = round(max(5, min(95, interest)), 1)

    offers = 3 + round(1.7 * sin(week_index * 0.31 + phase))
    offers = max(1, min(7, offers))
    return price, interest, offers


def ensure_showcase_demo_data():
    """Создаёт для десяти моделей три отдельные условные временные серии."""
    initialize_database()
    connection = get_connection()
    inserted = 0
    missing_products = []

    try:
        with connection:
            for spec in SHOWCASE_PRODUCTS:
                product = connection.execute(
                    """
                    SELECT p.id
                    FROM products p
                    JOIN tracked_items ti ON ti.id = p.tracked_item_id
                    WHERE ti.name = ? AND p.name = ?
                    """,
                    (spec["item"], spec["name"]),
                ).fetchone()

                if product is None:
                    missing_products.append(f'{spec["item"]}: {spec["name"]}')
                    continue

                product_id = product["id"]
                existing_metrics = {
                    row["metric"]
                    for row in connection.execute(
                        """
                        SELECT DISTINCT metric
                        FROM product_demo_observations
                        WHERE product_id = ?
                        """,
                        (product_id,),
                    ).fetchall()
                }

                for week_index in range(DEMO_WEEKS):
                    observed_at = (
                        DEMO_START_DATE + timedelta(weeks=week_index)
                    ).isoformat()
                    price, interest, offers = _demo_values(spec, week_index)

                    rows = (
                        (product_id, "demo_price", price, "RUB", "RUB", observed_at),
                        (
                            product_id,
                            "demo_interest",
                            interest,
                            "relative_demo_index_0_100",
                            None,
                            observed_at,
                        ),
                        (
                            product_id,
                            "demo_offers",
                            offers,
                            "illustrative_offer_count",
                            None,
                            observed_at,
                        ),
                    )
                    for row in rows:
                        cursor = connection.execute(
                            """
                            INSERT OR IGNORE INTO product_demo_observations
                                (product_id, metric, value, unit, currency, observed_at)
                            VALUES (?, ?, ?, ?, ?, ?)
                            """,
                            row,
                        )
                        inserted += cursor.rowcount

        if missing_products:
            raise RuntimeError(
                "Не найдены модели демонстрационной подборки: "
                + "; ".join(missing_products)
            )
        return {"inserted": inserted, "products": len(SHOWCASE_PRODUCTS)}
    finally:
        connection.close()


def get_demo_observations(product_id, metric):
    """Возвращает только условные значения отдельного демонстрационного ряда."""
    connection = get_connection()
    try:
        rows = connection.execute(
            """
            SELECT metric, value, unit, currency, observed_at
            FROM product_demo_observations
            WHERE product_id = ? AND metric = ?
            ORDER BY observed_at
            """,
            (product_id, metric),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()

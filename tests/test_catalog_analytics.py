"""Тесты порядка популярных моделей каталога."""

import unittest

from catalog_analytics import sort_products_by_popularity


class CatalogAnalyticsTests(unittest.TestCase):
    def test_published_trend_topics_appear_before_other_catalog_items(self):
        products = [
            {"item_name": "UNO", "product_name": "UNO Card Game", "offers_count": 4},
            {"item_name": "Фигурки blind box", "product_name": "SKULLPANDA", "offers_count": 1},
            {"item_name": "Labubu", "product_name": "Labubu Have a Seat", "offers_count": 2},
            {"item_name": "Антистресс-пельмень", "product_name": "Dumpling Squish", "offers_count": 5},
        ]

        ordered = sort_products_by_popularity(products)

        self.assertEqual(
            [product["item_name"] for product in ordered],
            ["Labubu", "Фигурки blind box", "Антистресс-пельмень", "UNO"],
        )

    def test_models_within_the_same_topic_are_sorted_by_offer_count(self):
        products = [
            {"item_name": "Labubu", "product_name": "Second model", "offers_count": 1},
            {"item_name": "Labubu", "product_name": "First model", "offers_count": 3},
        ]

        ordered = sort_products_by_popularity(products)

        self.assertEqual(
            [product["product_name"] for product in ordered],
            ["First model", "Second model"],
        )

    def test_empty_values_do_not_break_sorting(self):
        products = [
            {"item_name": None, "product_name": None, "offers_count": None},
            {"item_name": "Labubu", "product_name": "Labubu", "offers_count": 0},
        ]

        ordered = sort_products_by_popularity(products)

        self.assertEqual(ordered[0]["item_name"], "Labubu")


if __name__ == "__main__":
    unittest.main()

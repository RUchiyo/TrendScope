"""Unit-тесты расширенного поиска каталога."""

import unittest

from catalog_search import filter_catalog_products


class CatalogSearchTests(unittest.TestCase):
    def setUp(self):
        self.products = [
            {
                "item_name": "Imported compact gadget",
                "product_name": "Imported Mini Bluetooth Device",
                "brand": "Test brand",
                "series": "Mini devices",
                "description": "Small wireless speaker",
                "category": "Компактная электроника",
                "offers_count": 2,
            },
            {
                "item_name": "Mini toy",
                "product_name": "Mini figure",
                "brand": "Toy Maker",
                "series": "Collectibles",
                "description": "Small collectible figure",
                "category": "Коллекционные игрушки",
                "offers_count": 0,
            },
        ]

    def test_search_matches_brand_case_insensitively(self):
        result = filter_catalog_products(self.products, query="  TEST   BRAND ")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["product_name"], "Imported Mini Bluetooth Device")

    def test_search_matches_description_and_multiple_terms(self):
        result = filter_catalog_products(self.products, query="small wireless")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["brand"], "Test brand")

    def test_category_series_and_offers_filters_combine(self):
        result = filter_catalog_products(
            self.products,
            selected_series="Collectibles",
            selected_category="Коллекционные игрушки",
            only_with_offers=True,
        )
        self.assertEqual(result, [])

        result = filter_catalog_products(
            self.products,
            selected_series="Mini devices",
            selected_category="Компактная электроника",
            only_with_offers=True,
        )
        self.assertEqual(len(result), 1)


if __name__ == "__main__":
    unittest.main()

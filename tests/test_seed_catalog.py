import unittest

from database.seed import (
    CATALOG_PRODUCTS,
    TREND_PROFILES,
    TREND_WEEKS,
    _synthetic_interest_value,
    COMPACT_ELECTRONICS_ITEMS,
)


class RealCatalogTests(unittest.TestCase):
    def test_catalog_contains_62_model_cards(self):
        self.assertEqual(len(CATALOG_PRODUCTS), 62)

    def test_each_model_has_topic_name_brand_and_official_page(self):
        required_fields = ("item", "name", "brand", "series", "description", "official_url")

        for product in CATALOG_PRODUCTS:
            for field in required_fields:
                self.assertTrue(
                    product.get(field),
                    f"{product.get('name')}: поле {field} не заполнено",
                )

            self.assertTrue(
                product["official_url"].startswith("https://"),
                product["name"],
            )

    def test_all_topics_have_separate_demo_curves(self):
        topic_names = {product["item"] for product in CATALOG_PRODUCTS}

        self.assertEqual(len(topic_names), 60)
        self.assertEqual(topic_names, set(TREND_PROFILES))

    def test_replacements_are_specific_and_compact(self):
        products = {product["item"]: product for product in CATALOG_PRODUCTS}

        self.assertNotIn("Коллекционные роботы", products)
        self.assertNotIn("Pokémon TCG 30th Celebration", products)
        self.assertNotIn("Pokemon Trading Card Game", products)
        self.assertNotIn("Mini BarbieLand", products)
        self.assertIn("Антистресс-пельмень", products)
        dumpling = products["Антистресс-пельмень"]
        self.assertEqual(dumpling["name"], "Mystery Dumpling Squish Toy")
        self.assertIn("wildberries.ru/catalog/1388877628", dumpling["official_url"])

        mini_brands = products["Mini Brands Really Works Vinyl"]
        self.assertEqual(
            mini_brands["name"],
            "Mini Brands Really Works Vinyl Playset Series 1",
        )
        self.assertIn("13,2 × 9,2 × 14,1 см", mini_brands["description"])
        self.assertIn("zurutoys.com", mini_brands["official_url"])

        axolotl = products["5 Surprise A-Lot-A Axolotls"]
        self.assertEqual(
            axolotl["name"],
            "5 Surprise A-Lot-A Axolotls Single Capsule",
        )
        self.assertIn("9,5 × 9,5 × 9,5 см", axolotl["description"])

        pokemon_pack = products["Pokémon TCG Booster Pack"]
        self.assertEqual(
            pokemon_pack["name"],
            "Pokémon TCG: 30th Celebration Booster Pack",
        )
        self.assertIn("press.pokemon.com", pokemon_pack["official_url"])

    def test_compact_electronics_are_limited_to_eight_small_devices(self):
        self.assertEqual(len(COMPACT_ELECTRONICS_ITEMS), 8)
        catalogue_items = {product["item"] for product in CATALOG_PRODUCTS}
        self.assertTrue(COMPACT_ELECTRONICS_ITEMS.issubset(catalogue_items))

        for product in CATALOG_PRODUCTS:
            if product["item"] in COMPACT_ELECTRONICS_ITEMS:
                self.assertIn(
                    product["item"],
                    {
                        "REDMI Buds 6 Play",
                        "Soundcore Select 4 Go",
                        "Logitech Pebble Mouse 2",
                        "Phomemo D30",
                        "Xiaomi Smart Band 10",
                        "Anker Nano Charger",
                        "Xiaomi 22.5W Power Bank",
                        "UGREEN Nexode 30W",
                    },
                )

    def test_new_demo_profiles_have_distinct_shapes(self):
        # Для одинакового базового уровня всплеск, рост, comeback и steady
        # должны отличаться, а не попадать в одну ветку генератора.
        spike = [
            _synthetic_interest_value(w, "spike", 120, 45, 3, 0.2)
            for w in range(TREND_WEEKS)
        ]
        rise = [
            _synthetic_interest_value(w, "rise", 120, 45, 3, 0.2)
            for w in range(TREND_WEEKS)
        ]
        comeback = [
            _synthetic_interest_value(w, "comeback", 180, 45, 3, 0.2)
            for w in range(TREND_WEEKS)
        ]
        steady = [
            _synthetic_interest_value(w, "steady", 120, 45, 3, 0.2)
            for w in range(TREND_WEEKS)
        ]

        self.assertGreater(max(spike), spike[0] + 20)
        self.assertGreater(rise[-1], rise[0] + 20)
        self.assertGreater(comeback[-1], comeback[0] + 15)
        self.assertLess(max(steady) - min(steady), 15)

    def test_all_generated_values_stay_on_zero_to_one_hundred_scale(self):
        for index, (item_name, profile_data) in enumerate(TREND_PROFILES.items()):
            profile, center, amplitude, baseline = profile_data
            values = [
                _synthetic_interest_value(
                    week,
                    profile,
                    center,
                    amplitude,
                    baseline,
                    index * 0.63,
                )
                for week in range(TREND_WEEKS)
            ]

            self.assertEqual(len(values), TREND_WEEKS, item_name)
            self.assertTrue(
                all(0 <= value <= 100 for value in values),
                item_name,
            )


if __name__ == "__main__":
    unittest.main()

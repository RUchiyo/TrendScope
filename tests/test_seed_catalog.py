import unittest

from database.seed import (
    DEMO_PRODUCTS,
    EXTRA_DEMO_PRODUCTS,
    EXTRA_TREND_ITEM,
    TREND_PROFILES,
    TREND_WEEKS,
    _synthetic_interest_value,
)


class DemonstrationCatalogTests(unittest.TestCase):
    def test_catalog_contains_thirty_product_models(self):
        self.assertEqual(len(DEMO_PRODUCTS) + len(EXTRA_DEMO_PRODUCTS), 30)

    def test_thirty_distinct_topics_have_separate_demo_curves(self):
        topic_names = {product["item"] for product in DEMO_PRODUCTS}
        topic_names.update(product[0] for product in EXTRA_DEMO_PRODUCTS)
        topic_names.add(EXTRA_TREND_ITEM)

        self.assertEqual(len(topic_names), 30)
        self.assertEqual(topic_names, set(TREND_PROFILES))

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

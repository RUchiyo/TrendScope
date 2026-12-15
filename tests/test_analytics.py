import unittest

from analytics import calculate_price_statistics, format_price
from popularity import calculate_popularity_summary


class PriceStatisticsTests(unittest.TestCase):
    def test_population_statistics(self):
        result = calculate_price_statistics([10, 20, 30])
        self.assertEqual(result["count"], 3)
        self.assertEqual(result["mean"], 20)
        self.assertEqual(result["median"], 20)
        self.assertAlmostEqual(result["variance"], 200 / 3)
        self.assertAlmostEqual(result["std_dev"], 8.1649658093)

    def test_invalid_values_are_ignored(self):
        result = calculate_price_statistics([100, None, "bad", -1, float("nan")])
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["mean"], 100)

    def test_empty_input(self):
        self.assertIsNone(calculate_price_statistics([]))

    def test_format_price_uses_currency_code_and_decimal_places(self):
        self.assertEqual(format_price(26.99, "USD"), "26,99 USD")
        self.assertEqual(format_price(5.0, "RUB"), "5 ₽")
        self.assertEqual(format_price(1234.5, "EUR"), "1 234,50 EUR")
        self.assertEqual(format_price(None, "USD"), "—")


class PopularitySummaryTests(unittest.TestCase):
    def test_peak_and_recent_comparison(self):
        observations = [
            {"value": float(index), "observed_at": f"2026-{index:03d}"}
            for index in range(1, 28)
        ]
        result = calculate_popularity_summary(observations, recent_periods=13)

        self.assertEqual(result["observations_count"], 27)
        self.assertEqual(result["maximum"], 27)
        self.assertEqual(result["peak_date"], "2026-027")
        self.assertTrue(result["comparison_available"])
        self.assertGreater(result["difference"], 0)

    def test_zero_previous_average_has_no_percentage(self):
        observations = [
            {"value": 0, "observed_at": f"2026-{index:03d}"}
            for index in range(1, 14)
        ] + [
            {"value": 5, "observed_at": f"2026-{index:03d}"}
            for index in range(14, 27)
        ]
        result = calculate_popularity_summary(observations, recent_periods=13)

        self.assertEqual(result["difference"], 5)
        self.assertIsNone(result["percentage_change"])

    def test_empty_input(self):
        self.assertIsNone(calculate_popularity_summary([]))


if __name__ == "__main__":
    unittest.main()

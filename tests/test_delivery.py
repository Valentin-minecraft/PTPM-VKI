import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from delivery_service import calculate_delivery_cost

ERROR = (-1, "0000-00-00")


class TestDelivery(unittest.TestCase):

    def test_weight_over_50_returns_error(self):
        self.assertEqual(calculate_delivery_cost(51, 100, "обычный"), ERROR)

    def test_distance_over_5000_returns_error(self):
        self.assertEqual(calculate_delivery_cost(1, 5001, "обычный"), ERROR)

    def test_unknown_package_type_returns_error(self):
        self.assertEqual(calculate_delivery_cost(1, 100, "странный"), ERROR)

    def test_base_cost_for_light_parcel(self):
        # 200 + 100 * 5 = 700
        self.assertEqual(calculate_delivery_cost(1, 100, "обычный")[0], 700)

    def test_weight_10kg_multiplies_cost_by_1_2(self):
        self.assertEqual(calculate_delivery_cost(10, 100, "обычный")[0], 840)

    def test_weight_25kg_multiplies_cost_by_1_5(self):
        self.assertEqual(calculate_delivery_cost(25, 100, "обычный")[0], 1050)

    def test_fragile_parcel_adds_300(self):
        self.assertEqual(calculate_delivery_cost(1, 100, "хрупкий")[0], 1000)

    def test_dangerous_parcel_adds_1000(self):
        self.assertEqual(calculate_delivery_cost(1, 100, "опасный")[0], 1700)

    def test_delivery_date_for_1000km_is_two_days(self):
        self.assertEqual(calculate_delivery_cost(1, 1000, "обычный")[1], "2026-09-05")

    def test_express_is_more_expensive_than_regular(self):
        regular = calculate_delivery_cost(1, 100, "обычный")[0]
        express = calculate_delivery_cost(1, 100, "обычный", True)[0]
        self.assertGreater(express, regular)

    def test_express_cost_is_1_5_times_regular(self):
        # (200 + 500) * 1.5 = 1050
        self.assertEqual(calculate_delivery_cost(1, 100, "обычный", True)[0], 1050)

    def test_express_delivery_takes_at_least_one_day(self):
        self.assertEqual(calculate_delivery_cost(1, 100, "обычный", True)[1], "2026-09-04")


if __name__ == "__main__":
    unittest.main()

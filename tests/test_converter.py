import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from converter import Converter


class TestConverter(unittest.TestCase):

    # x >= 100.7 -> 1000
    def test_x_equal_100_7_returns_1000(self):
        self.assertEqual(Converter.do(100.7), 1000)

    def test_x_above_100_7_returns_1000(self):
        self.assertEqual(Converter.do(100.8), 1000)

    def test_very_big_x_returns_1000(self):
        self.assertEqual(Converter.do(99999.9), 1000)

    # 0 < x < 100.7 -> int(x)
    def test_x_just_below_100_7_returns_100(self):
        self.assertEqual(Converter.do(100.6), 100)

    def test_x_in_middle_returns_integer_part(self):
        self.assertEqual(Converter.do(65.7), 65)

    def test_x_just_above_zero_returns_0(self):
        self.assertEqual(Converter.do(0.1), 0)

    def test_x_equal_1_returns_1(self):
        self.assertEqual(Converter.do(1.0), 1)

    # x == 0 -> ValueError
    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)

    # -30.4 <= x < 0 -> int(x) - 5
    def test_x_just_below_zero_returns_minus_5(self):
        self.assertEqual(Converter.do(-0.1), -5)

    def test_x_minus_1_returns_minus_6(self):
        self.assertEqual(Converter.do(-1.0), -6)

    def test_x_in_middle_negative_returns_integer_part_minus_5(self):
        self.assertEqual(Converter.do(-15.7), -20)

    def test_x_equal_minus_30_4_returns_minus_35(self):
        self.assertEqual(Converter.do(-30.4), -35)

    # x <= -30.5 -> -2000
    def test_x_equal_minus_30_5_returns_minus_2000(self):
        self.assertEqual(Converter.do(-30.5), -2000)

    def test_x_below_minus_30_5_returns_minus_2000(self):
        self.assertEqual(Converter.do(-94.5), -2000)

    def test_very_small_x_returns_minus_2000(self):
        self.assertEqual(Converter.do(-99999.9), -2000)


if __name__ == "__main__":
    unittest.main()

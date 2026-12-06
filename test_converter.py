import unittest

from converter import Converter


class TestConverter(unittest.TestCase):
    def test_positive_values_below_upper_boundary(self):
        test_cases = [
            (0.1, 0),
            (1.9, 1),
            (65.7, 65),
            (100.0, 100),
            (100.6, 100),
        ]

        for x, expected in test_cases:
            with self.subTest(x=x):
                self.assertEqual(Converter.do(x), expected)

    def test_upper_boundary_and_values_above_it(self):
        test_cases = [
            (100.7, 1000),
            (100.8, 1000),
            (500.5, 1000),
            (1000.0, 1000),
        ]

        for x, expected in test_cases:
            with self.subTest(x=x):
                self.assertEqual(Converter.do(x), expected)

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)

    def test_negative_values_above_lower_boundary(self):
        test_cases = [
            (-0.1, -5),
            (-1.9, -6),
            (-10.5, -15),
            (-29.9, -34),
            (-30.4, -35),
        ]

        for x, expected in test_cases:
            with self.subTest(x=x):
                self.assertEqual(Converter.do(x), expected)

    def test_lower_boundary_and_values_below_it(self):
        test_cases = [
            (-30.5, -2000),
            (-30.6, -2000),
            (-94.5, -2000),
            (-1000.0, -2000),
        ]

        for x, expected in test_cases:
            with self.subTest(x=x):
                self.assertEqual(Converter.do(x), expected)


if __name__ == "__main__":
    unittest.main()
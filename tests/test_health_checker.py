import argparse
import unittest

from scripts.app_health_checker import positive_int


class PositiveIntegerArgumentTests(unittest.TestCase):
    def test_accepts_positive_integer(self):
        self.assertEqual(positive_int("1"), 1)
        self.assertEqual(positive_int("30"), 30)

    def test_rejects_zero(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            positive_int("0")

    def test_rejects_negative_integer(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            positive_int("-5")

    def test_rejects_non_integer(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            positive_int("five")


if __name__ == "__main__":
    unittest.main()

import argparse
import unittest

from slice_ctx.cli import non_negative_depth


class IntegerValidationTests(unittest.TestCase):
    def test_invalid_values_have_clear_error(self):
        for value in ("abc", "1.5", ""):
            with self.subTest(value=value), self.assertRaisesRegex(argparse.ArgumentTypeError, "non-negative integer"):
                non_negative_depth(value)

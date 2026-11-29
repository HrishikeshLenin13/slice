import unittest

from slice_ctx.slicer import SliceResult


class SliceOrderTests(unittest.TestCase):
    def test_order_is_an_independent_list(self):
        result = SliceResult("a", ["a", "b"], ["b"], [], [], [], True)
        order = result.symbols_in_order()
        order.reverse()
        order.append("c")
        self.assertEqual(result.symbols_in_order(), ["a", "b"])

from types import SimpleNamespace
import unittest

from slice_ctx.slicer import slice_for


class DepthValidationTests(unittest.TestCase):
    def test_negative_depth_rejected(self):
        graph = SimpleNamespace(symbols={})
        for kwargs in ({"callee_depth": -1}, {"caller_depth": -1}):
            with self.subTest(kwargs=kwargs), self.assertRaisesRegex(ValueError, "non-negative"):
                slice_for(graph, "target", **kwargs)

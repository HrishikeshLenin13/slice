import ast
import unittest
from slice_ctx.soundness import check_function


class ReturnedCallableTests(unittest.TestCase):
    def test_factory_return_call(self):
        node = ast.parse("def run(): return factory()()").body[0]
        self.assertFalse(check_function(node).sound)
        self.assertTrue(any("returned callable" in r for r in check_function(node).reasons))

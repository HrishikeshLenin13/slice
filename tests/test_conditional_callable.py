import ast
import unittest
from slice_ctx.soundness import check_function


class ConditionalCallableTests(unittest.TestCase):
    def test_conditional_call(self):
        report = check_function(ast.parse("def run(flag): return (a if flag else b)()").body[0])
        self.assertFalse(report.sound)
        self.assertTrue(any("conditional callable" in reason for reason in report.reasons))

import ast
import unittest
from slice_ctx.soundness import check_function


class QualifiedBuiltinTests(unittest.TestCase):
    def test_builtins_eval(self):
        report = check_function(ast.parse("def run(): return builtins.eval('1')").body[0])
        self.assertFalse(report.sound)
        self.assertTrue(any("builtins.eval" in reason for reason in report.reasons))

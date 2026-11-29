import ast
import unittest
from slice_ctx.soundness import check_function


class BooleanCallableTests(unittest.TestCase):
    def test_boolean_selected_target(self):
        report = check_function(ast.parse("def run(): return (a or b)()").body[0])
        self.assertFalse(report.sound)
        self.assertTrue(any("boolean-selected" in r for r in report.reasons))

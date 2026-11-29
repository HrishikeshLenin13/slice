import ast
import unittest

from slice_ctx.soundness import check_function


class NamedDispatchTests(unittest.TestCase):
    def test_assignment_expression_dispatch(self):
        node = ast.parse("def run(key):\n    if (handler := HANDLERS[key]):\n        return handler()\n").body[0]
        report = check_function(node)
        self.assertFalse(report.sound)
        self.assertTrue(any("dispatch table" in reason for reason in report.reasons))

import ast
import unittest

from slice_ctx.graph import _assigned_names


class AdditionalBindingTests(unittest.TestCase):
    def test_augmented_assignment(self):
        self.assertEqual(_assigned_names(ast.parse("def f():\n    count += 1\n").body[0]), {"count"})

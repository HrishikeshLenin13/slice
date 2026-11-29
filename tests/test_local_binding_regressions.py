import ast
import unittest

from slice_ctx.graph import _assigned_names


class BindingTests(unittest.TestCase):
    def test_unpacking_bindings(self):
        fn = ast.parse("def f():\n    a, (b, *rest) = values\n").body[0]
        self.assertEqual(_assigned_names(fn), {"a", "b", "rest"})

    def test_attribute_assignment_is_not_local_binding(self):
        fn = ast.parse("def f():\n    obj.attr = 1\n").body[0]
        self.assertEqual(_assigned_names(fn), set())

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

    def test_unpacking_loop_bindings(self):
        fn = ast.parse("def f():\n    for key, value in items:\n        pass\n").body[0]
        self.assertEqual(_assigned_names(fn), {"key", "value"})

    def test_unpacking_comprehension_bindings(self):
        fn = ast.parse("def f():\n    return [x for x, y in pairs]\n").body[0]
        self.assertEqual(_assigned_names(fn), {"x", "y"})

    def test_async_with_binding(self):
        fn = ast.parse("async def f():\n    async with resource() as value:\n        pass\n").body[0]
        self.assertEqual(_assigned_names(fn), {"value"})

    def test_unpacking_with_binding(self):
        fn = ast.parse("def f():\n    with resource() as (a, b):\n        pass\n").body[0]
        self.assertEqual(_assigned_names(fn), {"a", "b"})

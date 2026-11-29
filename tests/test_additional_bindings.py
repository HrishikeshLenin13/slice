import ast
import unittest

from slice_ctx.graph import _assigned_names


class AdditionalBindingTests(unittest.TestCase):
    def test_augmented_assignment(self):
        self.assertEqual(_assigned_names(ast.parse("def f():\n    count += 1\n").body[0]), {"count"})

    def test_assignment_expression(self):
        self.assertEqual(_assigned_names(ast.parse("def f():\n    if (value := read()): pass\n").body[0]), {"value"})

    def test_exception_binding(self):
        self.assertEqual(_assigned_names(ast.parse("def f():\n    try: pass\n    except ValueError as error: pass\n").body[0]), {"error"})

    def test_global_declaration_is_not_local(self):
        self.assertEqual(_assigned_names(ast.parse("def f():\n    global count\n    count += 1\n").body[0]), set())

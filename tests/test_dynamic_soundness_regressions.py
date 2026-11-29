import ast
import unittest

from slice_ctx.soundness import check_function


class DynamicImportTests(unittest.TestCase):
    def test_builtin_import_is_flagged(self):
        node = ast.parse("def load(name):\n    return __import__(name)\n").body[0]
        report = check_function(node)
        self.assertFalse(report.sound)
        self.assertTrue(any("__import__" in reason for reason in report.reasons))

    def test_ordinary_call_does_not_trigger_import_warning(self):
        node = ast.parse("def load(name):\n    return str(name)\n").body[0]
        self.assertTrue(check_function(node).sound)


class AnnotatedDispatchTests(unittest.TestCase):
    def test_annotated_dispatch_is_flagged(self):
        node = ast.parse("def run(key):\n    handler: object = HANDLERS[key]\n    return handler()\n").body[0]
        report = check_function(node)
        self.assertFalse(report.sound)
        self.assertTrue(any("dispatch table" in reason for reason in report.reasons))

    def test_annotation_without_subscript_stays_sound(self):
        node = ast.parse("def run():\n    handler: object = print\n    handler()\n").body[0]
        self.assertTrue(check_function(node).sound)


class AsyncHookTests(unittest.TestCase):
    def test_async_call_hook_is_flagged(self):
        node = ast.parse("async def __call__(self):\n    return 1\n").body[0]
        report = check_function(node)
        self.assertFalse(report.sound)
        self.assertTrue(any("__call__" in reason for reason in report.reasons))

    def test_ordinary_async_function_stays_sound(self):
        node = ast.parse("async def work():\n    return 1\n").body[0]
        self.assertTrue(check_function(node).sound)

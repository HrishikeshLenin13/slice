from types import SimpleNamespace
import unittest

from slice_ctx.slicer import SliceResult, render_slice


class CallerMembershipTests(unittest.TestCase):
    def test_caller_bodies_are_only_omitted_in_signature_mode(self):
        symbols = {"target": SimpleNamespace(id="target", kind="function", file_path="a.py", lineno=1, source="def target(): pass"), "caller": SimpleNamespace(id="caller", kind="function", file_path="a.py", lineno=2, source="def caller():\n    return target()")}
        graph = SimpleNamespace(symbols=symbols)
        result = SliceResult("target", ["target", "caller"], [], ["caller"], [], [], True)
        self.assertNotIn("return target()", render_slice(graph, result))
        self.assertIn("return target()", render_slice(graph, result, caller_signature_only=False))

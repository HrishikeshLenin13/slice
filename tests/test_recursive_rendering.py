from pathlib import Path
import tempfile
import unittest

from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo
from slice_ctx.slicer import slice_for, render_slice


class RecursiveRenderingTests(unittest.TestCase):
    def test_mutual_recursion_preserves_callee_body(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "demo.py"
            path.write_text("def a():\n    return b()\ndef b():\n    return a() + 42\n", encoding="utf-8")
            graph = RepoGraph(*parse_repo(root))
            result = slice_for(graph, "demo.a")
            self.assertIn("demo.b", result.callers)
            self.assertIn("demo.b", result.callees)
            self.assertIn("return a() + 42", render_slice(graph, result))

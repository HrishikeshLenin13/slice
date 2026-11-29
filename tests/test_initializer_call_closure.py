from pathlib import Path
import tempfile
import unittest
from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo
from slice_ctx.slicer import slice_for


class InitializerClosureTests(unittest.TestCase):
    def test_initializer_call_and_its_globals(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("BASE = 1\ndef make(): return BASE\nVALUE = make()\ndef run(): return VALUE\n", encoding="utf-8")
            graph = RepoGraph(*parse_repo(root))
            result = slice_for(graph, "demo.run")
            self.assertIn("demo.make", result.callees)
            self.assertIn("demo.BASE", result.global_refs)
            self.assertNotIn("demo.make", slice_for(graph, "demo.run", callee_depth=0).callees)

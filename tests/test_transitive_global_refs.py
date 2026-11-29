from pathlib import Path
import tempfile
import unittest
from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo
from slice_ctx.slicer import slice_for


class GlobalClosureTests(unittest.TestCase):
    def test_global_dependency_chain(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("A = 1\nB = A + 1\nC = B + 1\ndef run(): return C\n", encoding="utf-8")
            result = slice_for(RepoGraph(*parse_repo(root)), "demo.run")
            self.assertEqual(result.global_refs, ["demo.A", "demo.B", "demo.C"])

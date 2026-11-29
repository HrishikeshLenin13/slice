from pathlib import Path
import tempfile
import unittest
from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo
from slice_ctx.slicer import slice_for


class ClassHookTests(unittest.TestCase):
    def test_dynamic_class_hook_warns_constructor_slice(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("class Item:\n    def __getattr__(self, name): return 1\ndef run(): return Item()\n", encoding="utf-8")
            graph = RepoGraph(*parse_repo(root))
            self.assertFalse(graph.is_sound("demo.Item"))
            self.assertFalse(slice_for(graph, "demo.run").sound)

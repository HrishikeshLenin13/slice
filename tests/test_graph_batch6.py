from pathlib import Path
import tempfile
import unittest

from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo


class GraphTests(unittest.TestCase):
    def graph(self, source):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text(source, encoding="utf-8")
            return RepoGraph(*parse_repo(root))

    def test_global_initializer_edges(self):
        graph = self.graph("BASE = 2\ndef make(): return 1\nVALUE = BASE + make()\n")
        symbol = graph.symbols["demo.VALUE"]
        self.assertIn("demo.BASE", symbol.global_refs)
        self.assertIn("demo.make", symbol.calls)

    def test_dynamic_global_initializer(self):
        graph = self.graph("VALUE = eval('1')\n")
        self.assertFalse(graph.is_sound("demo.VALUE"))

    def test_class_qualified_static_method(self):
        graph = self.graph("class Item:\n    @staticmethod\n    def work(): pass\ndef run(): Item.work()\n")
        self.assertIn("demo.Item.work", graph.symbols["demo.run"].calls)

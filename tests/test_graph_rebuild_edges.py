from pathlib import Path
import tempfile
import unittest
from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo


class GraphRebuildTests(unittest.TestCase):
    def test_stale_edges_are_recomputed(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("def f(): return 1\n", encoding="utf-8")
            modules, symbols = parse_repo(root)
            symbols["demo.f"].calls.add("stale")
            graph = RepoGraph(modules, symbols)
            self.assertEqual(graph.symbols["demo.f"].calls, set())

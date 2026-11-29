from pathlib import Path
import tempfile
import unittest
from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo


class UnresolvedStarTests(unittest.TestCase):
    def test_invalid_relative_star_is_unsound(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("from ..other import *\ndef work(): pass\n", encoding="utf-8")
            graph = RepoGraph(*parse_repo(root))
            self.assertFalse(graph.is_sound("demo.work"))

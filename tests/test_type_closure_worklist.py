from pathlib import Path
import tempfile
import unittest

from slice_ctx.parser import parse_repo
from slice_ctx.graph import RepoGraph
from slice_ctx.slicer import slice_for


class TypeClosureTests(unittest.TestCase):
    def test_shared_ancestor_in_diamond_hierarchy(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "example.py"
            path.write_text("class Root: pass\nclass Left(Root): pass\nclass Right(Root): pass\nclass Leaf(Left, Right): pass\ndef use(x: Leaf): pass\n", encoding="utf-8")
            graph = RepoGraph(*parse_repo(root))
            result = slice_for(graph, "example.use")
            self.assertEqual(result.type_refs, ["example.Leaf", "example.Left", "example.Right", "example.Root"])
            self.assertEqual(result.included.count("example.Root"), 1)

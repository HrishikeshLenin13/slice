from pathlib import Path
import tempfile
import unittest

from slice_ctx.parser import parse_repo
from slice_ctx.graph import RepoGraph


class VariadicTypeReferenceTests(unittest.TestCase):
    def test_varargs_and_kwargs_annotations_are_dependencies(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "example.py"
            path.write_text("class Item: pass\nclass Option: pass\ndef run(*items: Item, **options: Option): pass\n", encoding="utf-8")
            graph = RepoGraph(*parse_repo(root))
            self.assertEqual(graph.symbols["example.run"].type_refs, {"example.Item", "example.Option"})

from pathlib import Path
import tempfile
import unittest
from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo


class QualifiedShadowingTests(unittest.TestCase):
    def test_module_binding_replaces_import(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "helper.py").write_text("def work(): pass\n", encoding="utf-8")
            (Path(root) / "main.py").write_text("import helper as h\nh = object()\ndef run(): h.work()\n", encoding="utf-8")
            graph = RepoGraph(*parse_repo(root))
            self.assertNotIn("helper.work", graph.symbols["main.run"].calls)

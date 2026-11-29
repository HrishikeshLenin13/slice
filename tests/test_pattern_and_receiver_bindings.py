from pathlib import Path
import tempfile
import unittest
from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo


class PatternBindingTests(unittest.TestCase):
    def graph(self, source):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text(source, encoding="utf-8")
            return RepoGraph(*parse_repo(root))

    def test_pattern_capture_shadows_module_global(self):
        graph = self.graph("VALUE = 1\ndef run(obj):\n    match obj:\n        case [VALUE, *rest]: return VALUE\n")
        self.assertNotIn("demo.VALUE", graph.symbols["demo.run"].global_refs)

    def test_mapping_rest_shadows_module_global(self):
        graph = self.graph("rest = 1\ndef run(obj):\n    match obj:\n        case {'x': x, **rest}: return rest\n")
        self.assertNotIn("demo.rest", graph.symbols["demo.run"].global_refs)

    def test_delete_binding_is_local(self):
        graph = self.graph("VALUE = 1\ndef run():\n    del VALUE\n    return VALUE\n")
        self.assertNotIn("demo.VALUE", graph.symbols["demo.run"].global_refs)

    def test_classmethod_receiver(self):
        graph = self.graph("class Item:\n    @classmethod\n    def run(cls): return cls.work()\n    @classmethod\n    def work(cls): return 1\n")
        self.assertIn("demo.Item.work", graph.symbols["demo.Item.run"].calls)

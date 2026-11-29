from pathlib import Path
import tempfile
import unittest
from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo


class ReceiverTests(unittest.TestCase):
    def test_nonstandard_receiver_and_static_self_parameter(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("class Item:\n    def work(self): pass\n    def run(this): this.work()\n    @staticmethod\n    def other(self): self.work()\n", encoding="utf-8")
            graph = RepoGraph(*parse_repo(root))
            self.assertIn("demo.Item.work", graph.symbols["demo.Item.run"].calls)
            self.assertNotIn("demo.Item.work", graph.symbols["demo.Item.other"].calls)

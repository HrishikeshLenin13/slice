from pathlib import Path
import tempfile
import unittest

from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo


class ImportResolutionTests(unittest.TestCase):
    def graph(self, files):
        with tempfile.TemporaryDirectory() as root:
            for name, source in files.items():
                path = Path(root) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(source, encoding="utf-8")
            return RepoGraph(*parse_repo(root))

    def test_module_alias_call(self):
        graph = self.graph({"helper.py": "def work(): pass\n", "main.py": "import helper as h\ndef run(): h.work()\n"})
        self.assertIn("helper.work", graph.symbols["main.run"].calls)

    def test_shadowed_import_is_not_resolved(self):
        graph = self.graph({"helper.py": "def work(): pass\n", "main.py": "import helper as h\ndef run(h): h.work()\n"})
        self.assertNotIn("helper.work", graph.symbols["main.run"].calls)

    def test_qualified_global(self):
        graph = self.graph({"helper.py": "VALUE = 42\n", "main.py": "import helper as h\ndef run(): return h.VALUE\n"})
        self.assertIn("helper.VALUE", graph.symbols["main.run"].global_refs)

    def test_local_import_shadows_module_function(self):
        graph = self.graph({"helper.py": "def work(): pass\n", "main.py": "def work(): pass\ndef run():\n    from helper import work\n    work()\n"})
        self.assertNotIn("main.work", graph.symbols["main.run"].calls)

    def test_unaliased_dotted_import(self):
        graph = self.graph({"pkg/helper.py": "def work(): pass\n", "main.py": "import pkg.helper\ndef run(): pkg.helper.work()\n"})
        self.assertIn("pkg.helper.work", graph.symbols["main.run"].calls)

    def test_nested_function_shadows_module_function(self):
        graph = self.graph({"main.py": "def work(): pass\ndef run():\n    def work(): pass\n    work()\n"})
        self.assertNotIn("main.work", graph.symbols["main.run"].calls)

    def test_local_callable_is_reported_unresolved(self):
        graph = self.graph({"main.py": "def run(callback): return callback()\n"})
        self.assertIn("callback", graph.symbols["main.run"].unresolved_calls)

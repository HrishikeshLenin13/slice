from pathlib import Path
import tempfile
import unittest

from slice_ctx.graph import RepoGraph
from slice_ctx.parser import parse_repo


class GraphDependencyTests(unittest.TestCase):
    def graph(self, source):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text(source, encoding="utf-8")
            return RepoGraph(*parse_repo(root))

    def test_reverse_definition_order(self):
        graph = self.graph("class Child(Parent):\n    def run(self): return self.work()\nclass Parent(Grandparent): pass\nclass Grandparent: pass\n")
        self.assertEqual(graph.symbols["demo.Parent"].bases, {"demo.Grandparent"})

    def test_nonclass_base_is_not_a_class_edge(self):
        graph = self.graph("def factory(): pass\nclass Child(factory()): pass\n")
        self.assertEqual(graph.symbols["demo.Child"].bases, set())

    def test_annotated_constructor(self):
        graph = self.graph("class Item:\n    def work(self): pass\ndef run():\n    item: Item = Item()\n    item.work()\n")
        self.assertIn("demo.Item.work", graph.symbols["demo.run"].calls)

    def test_grandparent_method(self):
        graph = self.graph("class Child(Parent):\n    def run(self): return self.work()\nclass Parent(Grandparent): pass\nclass Grandparent:\n    def work(self): pass\n")
        self.assertIn("demo.Grandparent.work", graph.symbols["demo.Child.run"].calls)

    def test_ambiguous_base_methods_remain_unresolved(self):
        graph = self.graph("class A:\n    def work(self): pass\nclass B:\n    def work(self): pass\nclass C(A, B):\n    def run(self): return self.work()\n")
        self.assertIn("self.work", graph.symbols["demo.C.run"].unresolved_calls)

    def test_inherited_annotated_receiver(self):
        graph = self.graph("class A:\n    def work(self): pass\nclass B(A): pass\ndef run(item: B): item.work()\n")
        self.assertIn("demo.A.work", graph.symbols["demo.run"].calls)

    def test_parameter_shadows_module_function(self):
        graph = self.graph("def work(): pass\ndef run(work): work()\n")
        self.assertNotIn("demo.work", graph.symbols["demo.run"].calls)

    def test_multiple_inheritance_mro_not_guessed(self):
        graph = self.graph("class Root:\n    def work(self): pass\nclass A(Root): pass\nclass B:\n    def work(self): pass\nclass C(A, B):\n    def run(self): self.work()\n")
        self.assertIn("self.work", graph.symbols["demo.C.run"].unresolved_calls)

    def test_nonclass_annotation_not_used_as_receiver_type(self):
        graph = self.graph("def factory(): pass\ndef run(item: factory): item.work()\n")
        self.assertIn("item.work", graph.symbols["demo.run"].unresolved_calls)

    def test_quoted_forward_annotation(self):
        graph = self.graph("class Item: pass\ndef run(item: 'Item') -> 'Item': return item\n")
        self.assertIn("demo.Item", graph.symbols["demo.run"].type_refs)

    def test_nested_global_does_not_override_outer_local(self):
        graph = self.graph("VALUE = 1\ndef outer():\n    VALUE = 2\n    def inner():\n        global VALUE\n    return VALUE\n")
        self.assertNotIn("demo.VALUE", graph.symbols["demo.outer"].global_refs)

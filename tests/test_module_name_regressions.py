import os
import unittest

from slice_ctx.parser import _module_name_for


class ModuleNameTests(unittest.TestCase):
    def test_initializer_suffix_in_regular_module(self):
        root = os.path.abspath("repo")
        path = os.path.join(root, "pkg", "custom__init__.py")
        self.assertEqual(_module_name_for(root, path), "pkg.custom__init__")

    def test_package_initializer(self):
        root = os.path.abspath("repo")
        path = os.path.join(root, "pkg", "__init__.py")
        self.assertEqual(_module_name_for(root, path), "pkg")

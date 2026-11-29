import unittest
from slice_ctx.parser import EXCLUDED_DIRECTORIES


class ExclusionsTests(unittest.TestCase):
    def test_exclusions_are_immutable_and_include_virtualenvs(self):
        self.assertIsInstance(EXCLUDED_DIRECTORIES, frozenset)
        self.assertTrue({".git", ".venv", ".tox"} <= EXCLUDED_DIRECTORIES)

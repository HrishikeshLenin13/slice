from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from slice_ctx.cli import main


class SuggestionTests(unittest.TestCase):
    def test_case_typo_suggests_known_symbol(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("def Example(): pass\n", encoding="utf-8")
            errors = StringIO()
            with redirect_stderr(errors):
                status = main(["analyze", root, "--target", "demo.example"])
            self.assertEqual(status, 1)
            self.assertIn("demo.Example", errors.getvalue())

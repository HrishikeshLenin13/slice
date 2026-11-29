from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from slice_ctx.cli import main


class BudgetWarningTests(unittest.TestCase):
    def test_text_budget_warning(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("def work(): pass\n", encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                status = main(["analyze", root, "--target", "demo.work", "--max-symbols", "0", "--max-tokens", "0"])
            self.assertEqual(status, 4)
            self.assertIn("symbol budget exceeded", output.getvalue())
            self.assertIn("token budget exceeded", output.getvalue())

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from slice_ctx.cli import main


class FullCallerTests(unittest.TestCase):
    def test_full_callers_option(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("def target(): return 1\ndef caller():\n    return target() + 42\n", encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                status = main(["analyze", root, "--target", "demo.target", "--json", "--include-source", "--full-callers"])
            self.assertEqual(status, 0)
            self.assertIn("return target() + 42", json.loads(output.getvalue())["source"])

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from slice_ctx.cli import main


class OutputSafetyTests(unittest.TestCase):
    def test_source_file_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "demo.py"
            source = "def f(): return 1\n"
            path.write_text(source, encoding="utf-8")
            with redirect_stderr(StringIO()):
                status = main(["symbols", root, "--output", str(path)])
            self.assertEqual(status, 1)
            self.assertEqual(path.read_text(encoding="utf-8"), source)

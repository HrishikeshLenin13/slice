from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from slice_ctx.cli import main


class SessionSourceSafetyTests(unittest.TestCase):
    def test_source_file_is_not_overwritten_by_session(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "demo.py"
            source = "def f(): return 1\n"
            path.write_text(source, encoding="utf-8")
            with redirect_stderr(StringIO()), redirect_stdout(StringIO()):
                status = main(["analyze", root, "--target", "demo.f", "--session", str(path)])
            self.assertEqual(status, 1)
            self.assertEqual(path.read_text(encoding="utf-8"), source)

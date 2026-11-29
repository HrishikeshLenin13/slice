from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from slice_ctx.cli import main


class OutputSessionCollisionTests(unittest.TestCase):
    def test_shared_destination_is_rejected_without_writing(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("def f(): return 1\n", encoding="utf-8")
            cache = Path(root) / "session.json"
            cache.write_text("{}", encoding="utf-8")
            with redirect_stderr(StringIO()):
                status = main(["analyze", root, "--target", "demo.f", "--session", str(cache), "--output", str(cache)])
            self.assertEqual(status, 1)
            self.assertEqual(cache.read_text(encoding="utf-8"), "{}")

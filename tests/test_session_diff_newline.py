from pathlib import Path
import tempfile
import unittest

from slice_ctx.session import Session


class SessionDiffTests(unittest.TestCase):
    def test_no_final_newline_keeps_diff_lines_separate(self):
        with tempfile.TemporaryDirectory() as root:
            session = Session(str(Path(root) / "cache.json"))
            session.get_context_unit("demo.py", "before")
            unit = session.get_context_unit("demo.py", "after")
            self.assertIn("-before\n", unit.payload)
            self.assertIn("+after\n", unit.payload)
            self.assertIn("No newline at end of file", unit.payload)

import tempfile
import unittest
from pathlib import Path

from slice_ctx.session import Session


class SessionPhysicalLineTests(unittest.TestCase):
    def test_unicode_separator_is_not_a_patch_line_boundary(self):
        with tempfile.TemporaryDirectory() as root:
            session = Session(str(Path(root) / "cache.json"))
            session.get_context_unit("demo.py", 'x = "a\u2028b"\n')
            diff = session.get_context_unit("demo.py", 'x = "a\u2028c"\n').payload
        self.assertIn('@@ -1 +1 @@\n-x = "a\u2028b"\n+x = "a\u2028c"\n', diff)
        self.assertNotIn("No newline at end of file", diff)

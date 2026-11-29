from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from slice_ctx.session import Session


class SessionCollisionTests(unittest.TestCase):
    def test_equal_fingerprints_do_not_hide_changed_source(self):
        with tempfile.TemporaryDirectory() as root, patch("slice_ctx.session._hash", return_value="same"):
            session = Session(str(Path(root) / "session.json"))
            self.assertEqual(session.get_context_unit("demo.py", "before\n").status, "new")
            unit = session.get_context_unit("demo.py", "after\n")
            self.assertEqual(unit.status, "changed")
            self.assertIn("+after", unit.payload)

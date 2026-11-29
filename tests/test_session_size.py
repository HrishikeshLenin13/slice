from pathlib import Path
import tempfile
import unittest
from slice_ctx.session import Session


class SessionSizeTests(unittest.TestCase):
    def test_size_tracks_unique_entries(self):
        with tempfile.TemporaryDirectory() as root:
            session = Session(str(Path(root) / "cache.json"))
            self.assertEqual(len(session), 0)
            session.get_context_unit("a", "old")
            session.get_context_unit("a", "new")
            session.get_context_unit("b", "other")
            self.assertEqual(len(session), 2)
            session.discard("a")
            self.assertEqual(len(session), 1)

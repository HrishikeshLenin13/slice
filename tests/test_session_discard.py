from pathlib import Path
import tempfile
import unittest
from slice_ctx.session import Session


class SessionDiscardTests(unittest.TestCase):
    def test_discard_persists_after_save(self):
        with tempfile.TemporaryDirectory() as root:
            path = str(Path(root) / "cache.json")
            session = Session(path)
            session.get_context_unit("a", "source")
            session.get_context_unit("b", "other")
            self.assertTrue(session.discard("a"))
            self.assertFalse(session.discard("a"))
            session.save()
            restored = Session(path)
            self.assertEqual(restored.get_context_unit("a", "source").status, "new")
            self.assertEqual(restored.get_context_unit("b", "other").status, "unchanged")

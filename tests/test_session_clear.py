from pathlib import Path
import tempfile
import unittest
from slice_ctx.session import Session


class SessionClearTests(unittest.TestCase):
    def test_clear_persists_empty_cache(self):
        with tempfile.TemporaryDirectory() as root:
            path = str(Path(root) / "cache.json")
            session = Session(path)
            session.get_context_unit("a", "1")
            session.get_context_unit("b", "2")
            self.assertEqual(session.clear(), 2)
            self.assertEqual(session.clear(), 0)
            session.save()
            self.assertEqual(Session(path).as_dict(), {})

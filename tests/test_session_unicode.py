import json
from pathlib import Path
import tempfile
import unittest

from slice_ctx.session import Session, _hash


class SessionUnicodeTests(unittest.TestCase):
    def test_lone_surrogate_does_not_discard_valid_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "session.json"
            path.write_text(json.dumps({
                "bad.py": {"hash": "invalid", "content": "\ud800"},
                "good.py": {"hash": _hash("valid"), "content": "valid"},
            }), encoding="utf-8")
            session = Session(str(path))
            self.assertEqual(session.get_context_unit("bad.py", "new").status, "new")
            self.assertEqual(session.get_context_unit("good.py", "valid").status, "unchanged")

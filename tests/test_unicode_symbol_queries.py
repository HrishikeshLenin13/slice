from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from slice_ctx.cli import main


class UnicodeQueryTests(unittest.TestCase):
    def test_casefold_matches_non_ascii_identifiers(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("def straße(): pass\n", encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["symbols", root, "--query", "STRASSE", "--json"]), 0)
            self.assertEqual(json.loads(output.getvalue())["symbols"], ["demo.straße"])

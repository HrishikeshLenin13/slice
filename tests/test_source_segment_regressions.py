import tempfile
from pathlib import Path
import unittest

from slice_ctx.parser import parse_module


class SourceSegmentTests(unittest.TestCase):
    def test_vertical_tab_in_literal_does_not_shift_ast_offsets(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "example.py"
            source = 'VALUE = """first\vsecond"""\ndef f():\n    return 7\n'
            path.write_text(source, encoding="utf-8")
            _, symbols = parse_module(root, str(path))
            self.assertEqual(symbols["example.VALUE"].source, 'VALUE = """first\vsecond"""')
            self.assertEqual(symbols["example.f"].source, "def f():\n    return 7")

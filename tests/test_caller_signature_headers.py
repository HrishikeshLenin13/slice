import unittest
from slice_ctx.slicer import _caller_signature


class HeaderTests(unittest.TestCase):
    def test_multiline_signature(self):
        source = "def caller(\n    arg: dict[str, int],\n) -> int:\n    return 42"
        self.assertEqual(_caller_signature(source), "def caller(\n    arg: dict[str, int],\n) -> int:")

    def test_inline_body_removed(self):
        self.assertEqual(_caller_signature("async def caller(): return 42"), "async def caller():")

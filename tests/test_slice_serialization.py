import json
import unittest
from slice_ctx.slicer import SliceResult


class SliceSerializationTests(unittest.TestCase):
    def test_snapshot_is_independent(self):
        result = SliceResult("a", ["a"], [], [], [], [], False, {"a": ["reason"]})
        snapshot = json.loads(json.dumps(result.to_dict()))
        snapshot["included"].append("b")
        snapshot["unsound_reasons"]["a"].clear()
        self.assertEqual(result.included, ["a"])
        self.assertEqual(result.unsound_reasons, {"a": ["reason"]})

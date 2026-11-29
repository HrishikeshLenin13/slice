import unittest
from unittest.mock import patch
from slice_ctx.session import Session


class CacheRaceTests(unittest.TestCase):
    def test_disappearing_cache_is_empty(self):
        with patch("slice_ctx.session.os.path.exists", return_value=True), patch("builtins.open", side_effect=FileNotFoundError):
            self.assertEqual(Session("cache.json").as_dict(), {})

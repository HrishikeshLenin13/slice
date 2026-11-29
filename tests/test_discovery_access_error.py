import unittest
from unittest.mock import patch
from slice_ctx.parser import discover_py_files


class WalkErrorTests(unittest.TestCase):
    def test_discovery_does_not_silently_ignore_inaccessible_directory(self):
        def walk(path, *, onerror):
            onerror(PermissionError("denied"))
        with patch("slice_ctx.parser.os.walk", side_effect=walk):
            with self.assertRaises(PermissionError):
                discover_py_files("repo")

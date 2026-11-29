from pathlib import Path
import tempfile
import unittest

from slice_ctx.parser import discover_py_files


class SymlinkDiscoveryTests(unittest.TestCase):
    def test_external_file_symlink_is_excluded(self):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as external:
            actual = Path(root) / "actual.py"
            actual.touch()
            target = Path(external) / "private.py"
            target.touch()
            try:
                (Path(root) / "linked.py").symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unavailable")
            self.assertEqual(discover_py_files(root), [str(actual)])

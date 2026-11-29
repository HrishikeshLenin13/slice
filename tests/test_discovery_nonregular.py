import os
from pathlib import Path
import tempfile
import unittest

from slice_ctx.parser import discover_py_files


class NonregularDiscoveryTests(unittest.TestCase):
    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO unavailable")
    def test_named_pipe_is_not_treated_as_source(self):
        with tempfile.TemporaryDirectory() as root:
            actual = Path(root) / "real.py"
            actual.touch()
            os.mkfifo(Path(root) / "pipe.py")
            self.assertEqual(discover_py_files(root), [str(actual)])

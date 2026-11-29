from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from slice_ctx.cli import main


class MissingTargetTests(unittest.TestCase):
    def test_missing_target_skips_graph(self):
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / "demo.py").write_text("def f(): pass\n", encoding="utf-8")
            with patch("slice_ctx.cli.RepoGraph") as graph, redirect_stderr(StringIO()):
                self.assertEqual(main(["analyze", root, "--target", "missing"]), 1)
            graph.assert_not_called()

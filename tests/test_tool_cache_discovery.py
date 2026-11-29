from pathlib import Path
import tempfile
import unittest

from slice_ctx.parser import discover_py_files


class ToolCacheDiscoveryTests(unittest.TestCase):
    def test_tool_generated_python_is_not_discovered(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root)
            real = base / "actual.py"
            real.touch()
            for name in (".tox", ".nox", ".pytest_cache", ".mypy_cache", ".ruff_cache"):
                folder = base / name
                folder.mkdir()
                (folder / "generated.py").touch()
            self.assertEqual(discover_py_files(root), [str(real)])

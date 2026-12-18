import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from dirscope import scan


class DirScopeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_empty_directory(self):
        self.assertEqual(scan(self.root), {
            "files": 0, "bytes": 0, "extensions": {}, "warnings": []
        })

    def test_recursive_grouping(self):
        nested = self.root / "子目录"
        nested.mkdir()
        (self.root / "one.TXT").write_bytes(b"abc")
        (nested / "two.txt").write_bytes(b"12345")
        (nested / "README").touch()
        (nested / "example.csv").write_bytes(b"a,b\n")
        result = scan(self.root)
        self.assertEqual((result["files"], result["bytes"]), (4, 12))
        self.assertEqual(list(result["extensions"]), [".txt", ".csv", "(none)"])
        self.assertEqual(result["extensions"][".txt"], {"files": 2, "bytes": 8})
        self.assertEqual(result["warnings"], [])

    def test_json_and_invalid_directory(self):
        script = Path(__file__).with_name("dirscope.py")
        (self.root / "one.txt").write_bytes(b"abc")
        good = subprocess.run([sys.executable, str(script), str(self.root), "--json"],
                              capture_output=True, check=True)
        self.assertEqual(json.loads(good.stdout)["bytes"], 3)
        bad = subprocess.run([sys.executable, str(script), str(self.root / "missing")],
                             capture_output=True)
        self.assertEqual(bad.returncode, 2)

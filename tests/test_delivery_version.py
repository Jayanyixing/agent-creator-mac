"""Exercise delivery records through their installed CLI with no CAD dependencies."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

CLI = Path(__file__).resolve().parents[1] / "skills/agent-creator-mac/scripts/delivery_version.py"
sys.path.insert(0, str(CLI.parent))
import delivery_version


class DeliveryVersionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "项目 A"
        self.folder.mkdir()
        self.dwg = self.folder / "平面.dwg"
        self.pdf = self.folder / "平面.pdf"
        self.dwg.write_bytes(b"DWG test bytes")
        self.pdf.write_bytes(b"PDF test bytes")
        self.receipt = self.folder / "复核.json"

    def cli(self, expected, *args):
        result = subprocess.run([sys.executable, str(CLI), *map(str, args)], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def record(self):
        return self.cli(0, "record", self.receipt, "--review", self.dwg, "布局 A-01",
                        "--review", self.pdf, "第 2 页，轴网")

    def test_scopes_hashes_relocation_and_changed_files(self):
        self.record()
        saved = json.loads(self.receipt.read_bytes())["files"]
        self.assertEqual(saved[self.pdf.name], {"scope": "第 2 页，轴网",
                                               "sha256": hashlib.sha256(self.pdf.read_bytes()).hexdigest()})
        moved = self.folder.rename(self.root / "moved")
        receipt = moved / self.receipt.name
        self.assertEqual(self.cli(0, "verify", receipt)["status"], "matched")
        (moved / self.pdf.name).write_bytes(b"replotted")
        (moved / self.dwg.name).unlink()
        results = self.cli(1, "verify", receipt)["files"]
        self.assertEqual({r["file"]: r["status"] for r in results},
                         {self.dwg.name: "missing", self.pdf.name: "changed"})
        self.assertEqual(results[1]["scope"], "第 2 页，轴网")

    def test_failure_preserves_existing_receipt_and_inputs(self):
        self.cli(2, "record", self.receipt, "--review", self.pdf, "页 1", "--review", "missing", "布局")
        self.assertFalse(self.receipt.exists())
        self.record()
        original = self.receipt.read_bytes()
        self.cli(2, "record", self.receipt, "--review", self.dwg, "布局 B")
        self.assertEqual(self.receipt.read_bytes(), original)
        self.cli(2, "record", self.pdf, "--review", self.pdf, "页 1")
        self.assertEqual(self.pdf.read_bytes(), b"PDF test bytes")

    def test_invalid_record_cannot_match(self):
        for value in [{}, {"schema_version": 1, "files": {}},
                      {"schema_version": 1, "files": {"x.pdf": {"sha256": "bad", "scope": "图纸"}}}]:
            self.receipt.write_text(json.dumps(value))
            self.assertEqual(self.cli(2, "verify", self.receipt)["status"], "pending")

    def test_volume_without_hard_links(self):
        # exFAT and many NAS shares refuse os.link; recording must still work and never overwrite.
        reviews = [(str(self.pdf), "第 2 页")]
        with patch.object(delivery_version.os, "link", side_effect=PermissionError("no hard links")):
            result, code = delivery_version.record(self.receipt, reviews)
            self.assertEqual((code, result["status"]), (0, "recorded"))
            original = self.receipt.read_bytes()
            with self.assertRaises(FileExistsError):
                delivery_version.record(self.receipt, [(str(self.dwg), "布局 B")])
        self.assertEqual(self.receipt.read_bytes(), original)
        self.assertEqual(list(self.folder.glob("tmp*")), [])
        self.assertEqual(self.cli(0, "verify", self.receipt)["status"], "matched")


if __name__ == "__main__":
    unittest.main()

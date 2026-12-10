"""Conversion failure paths, without an AutoCAD installation."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/agent-creator-mac/scripts"
sys.path.insert(0, str(SCRIPTS))
import dxf_to_dwg as converter

READBACK = """__CAD_INSUNITS=4
__CAD_TOTAL=1
__CAD_MODEL=1
__CAD_LAYOUT=Model
__CAD_LAYOUT=图纸一
__CAD_LAYOUT_COUNT=2
"""


class DeliveryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.src = self.folder / "project.dxf"
        self.dst = self.folder / "project.dwg"
        self.src.write_bytes(b"DXF source")
        self.dst.write_bytes(b"previous delivery")

    def convert(self, output_readback):
        def console(binary, drawing, script, folder, readonly, timeout):
            if readonly:
                return output_readback
            (folder / "out.dwg").write_bytes(b"AC1032test output")
            return READBACK

        with patch.object(converter, "find_accoreconsole", return_value="stub"), \
             patch.object(converter, "run_console", side_effect=console):
            return converter.dxf_to_dwg(self.src, self.dst)

    def test_invalid_destinations(self):
        hardlink = self.folder / "alias.dwg"
        os.link(self.src, hardlink)
        symlink = self.folder / "link.dwg"
        symlink.symlink_to(self.src)
        directory = self.folder / "dir.dwg"
        directory.mkdir()
        with patch.object(converter, "find_accoreconsole") as lookup:
            for dst in (self.src, hardlink, symlink, directory, self.folder / "bad.pdf"):
                with self.subTest(dst=dst), self.assertRaises((ValueError, IsADirectoryError)):
                    converter.dxf_to_dwg(self.src, dst)
            lookup.assert_not_called()
        self.assertEqual(self.src.read_bytes(), b"DXF source")

    def test_output_must_match_source(self):
        for result in ("", READBACK.replace("__CAD_LAYOUT=图纸一\n", ""),
                       READBACK.replace("INSUNITS=4", "INSUNITS=1"),
                       READBACK.replace("图纸一", "Other"),
                       READBACK.replace("TOTAL=1", "TOTAL=2"),
                       READBACK.replace("MODEL=1", "MODEL=0")):
            with self.subTest(result=result), self.assertRaises(RuntimeError):
                self.convert(result)
            self.assertEqual(self.dst.read_bytes(), b"previous delivery")
        self.assertEqual(self.convert(READBACK)["layouts"], ["Model", "图纸一"])
        self.assertEqual(self.dst.read_bytes(), b"AC1032test output")

    def test_interrupted_staging_preserves_last_delivery(self):
        def interrupted_copy(src, dst):
            Path(dst).write_bytes(b"partial")
            raise OSError("destination volume full")

        with patch.object(converter.shutil, "move", side_effect=interrupted_copy):
            with self.assertRaises(OSError):
                self.convert(READBACK)
        self.assertEqual(self.dst.read_bytes(), b"previous delivery")
        self.assertEqual(set(self.folder.iterdir()), {self.src, self.dst})


# Stands in for AcCoreConsole: SAVEAS writes the path named in the script, every run prints READBACK.
FAKE_CONSOLE = """#!{python}
import os, re, sys
from pathlib import Path
script = Path(sys.argv[sys.argv.index("/s") + 1]).read_text(encoding="utf-8")
target = re.search(r'"_.SAVEAS" "[^"]+" "([^"]+)"', script)
if target:
    Path(target[1]).write_bytes(b"AC1032fake dwg")
readback = {readback!r}
if "/readonly" in sys.argv:
    readback = readback.replace("TOTAL=1", "TOTAL=" + os.environ.get("FAKE_DWG_TOTAL", "1"))
print(readback)
"""


class CommandLineTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.src = self.folder / "项目 图纸.dxf"
        self.dst = self.folder / "项目 图纸.dwg"
        self.src.write_bytes(b"DXF source")
        self.dst.write_bytes(b"previous delivery")
        self.console = self.folder / "AcCoreConsole"
        self.console.write_text(FAKE_CONSOLE.format(python=sys.executable, readback=READBACK), encoding="utf-8")
        self.console.chmod(0o755)

    def cli(self, *args, **env):
        result = subprocess.run([sys.executable, str(SCRIPTS / "dxf_to_dwg.py"), *map(str, args)],
                                env={**os.environ, "ACCORECONSOLE_BIN": str(self.console), **env},
                                capture_output=True, text=True)
        return result.returncode, json.loads(result.stdout)

    def test_json_report_and_exit_codes(self):
        code, report = self.cli(self.src, self.dst)
        self.assertEqual((code, report["status"], report["total_entities"]), (0, "ok", 1))
        self.assertEqual(report["source"]["layouts"], ["Model", "图纸一"])
        self.assertEqual(self.dst.read_bytes(), b"AC1032fake dwg")

    def test_entity_count_change_keeps_previous_dwg(self):
        code, report = self.cli(self.src, self.dst, FAKE_DWG_TOTAL="0")
        self.assertEqual((code, report["status"]), (1, "failed"))
        self.assertIn("total_entities", report["reason"])
        self.assertEqual(self.dst.read_bytes(), b"previous delivery")

    def test_input_and_console_problems(self):
        self.assertEqual(self.cli(self.folder / "missing.dxf", self.dst)[0], 2)
        code, report = self.cli(self.src, self.dst, ACCORECONSOLE_BIN=str(self.folder / "none"))
        self.assertEqual((code, report["status"]), (2, "error"))
        self.assertEqual(self.dst.read_bytes(), b"previous delivery")


if __name__ == "__main__":
    unittest.main()

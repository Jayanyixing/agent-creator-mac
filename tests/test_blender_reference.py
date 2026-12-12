"""Repeatable fixtures for the reference skills. No project files or live connections."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "agent-creator-mac"
WORK = SKILL / "blender-workbench" / "scripts"
DIMENSIONS = SKILL / "blender-reference-scene" / "scripts" / "check_dimensions.py"
RUNNER = SKILL / "blender-skills" / "blender-core" / "scripts" / "run_in_blender.py"
BLENDER = os.environ.get("BLENDER_EXE", "/Applications/Blender.app/Contents/MacOS/Blender")


class LocalChecks(unittest.TestCase):
    def test_backup_only_on_explicit_change(self):
        sync = runpy.run_path(str(SKILL / "scripts/blender_mcp_addon.py"))["sync"]
        old = "bl_info = {}\nblendermcp_port = 9877\nADDON_PROTOCOL_VERSION = 16\n"
        new = old.replace("16", "19")
        with tempfile.TemporaryDirectory() as folder:
            backup = Path(folder) / "backups"
            addon = Path(folder) / "blender_mcp.py"
            addon.write_text(old)
            self.assertFalse(sync(addon, new, False, backup)["matches"])
            self.assertEqual(addon.read_text(), old)
            self.assertFalse(backup.exists())
            info = sync(addon, new, True, backup)
            self.assertEqual(Path(info["backup"]).read_text(), old)
            self.assertEqual(addon.read_text(), new)
            self.assertFalse(sync(addon, new, True, backup)["changed"])
            with self.assertRaises(ValueError):
                sync(addon, old, True, backup)

    def test_tilt_and_local_ridge(self):
        measure = runpy.run_path(str(WORK / "section_probe.py"))["section"]
        radii = [1, 2, 3]
        self.assertEqual(measure(radii, [2, 4, 6])["bulge"], 0)
        self.assertEqual(measure(radii, [2, 5, 6])["bulge"], 1)
        self.assertAlmostEqual(measure(radii, [1, 2, 1])["turn_deg"], 90)
        self.assertIsNone(measure(radii, [1, None, 1]))

    def test_tool_discovery(self):
        data = json.loads(subprocess.check_output([sys.executable, RUNNER, "--list"]))
        self.assertTrue({"qa_check", "camera_frame", "check_export", "composite", "splat"} <= data["tools"].keys())


@unittest.skipUnless(Path(BLENDER).is_file(), "requires local Blender")
class RealBlender(unittest.TestCase):
    def test_measured_opening_and_inferred_width(self):
        # Opposing faces at x = -0.45 and +0.45, with an applied world scale of one metre.
        build = """
import bpy
bpy.context.scene.unit_settings.system = 'METRIC'
for sign, name in [(-1,'Left'), (1,'Right')]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sign*.5,0,0))
    jamb = bpy.context.object
    jamb.scale.x = .1
    jamb.name = name
"""
        known = dict(name="clearance", axis="X", source="survey", basis="known",
                     target_mm=900, tolerance_mm=0.1)
        known.update({"from": ["Left", "max"], "to": ["Right", "min"]})
        guess = dict(name="depth", axis="Y", source="photo", basis="inferred", target_mm=600)
        guess.update({"from": ["Left", "min"], "to": ["Left", "max"]})
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "geometry"
            report = out / "scene-probe.json"
            spec = Path(folder) / "rules.json"
            subprocess.run([BLENDER, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1",
                            "--python-expr", build, "--python", WORK / "scene_probe.py", "--", "--no-render",
                            "--out", out, "--objects", "Left", "Right"], check=True, stdout=subprocess.PIPE)

            def check(items, expected_code, factor=1000):
                spec.write_text(json.dumps({"checks": items, "mm_per_unit": factor}))
                result = subprocess.run([sys.executable, DIMENSIONS, report, spec], capture_output=True, text=True)
                self.assertEqual(result.returncode, expected_code, result.stderr + result.stdout)
                return json.loads(result.stderr if expected_code == 2 else result.stdout)

            result = check([known, guess], 0)
            self.assertEqual(result["checked"], 1)
            self.assertAlmostEqual(result["measurements"][0]["measured_mm"], 900, places=2)
            self.assertIsNone(result["measurements"][1]["pass"])
            self.assertFalse(check([dict(known, target_mm=910)], 3)["pass"])
            self.assertIsNone(check([guess], 3)["pass"])
            self.assertFalse(check([known], 2, factor=1)["ok"])
            self.assertFalse(check([dict(known, to=["Unknown", "min"])], 2)["ok"])
            raw = json.loads(report.read_text())
            raw["status"] = "in_progress"
            report.write_text(json.dumps(raw))
            self.assertFalse(check([known], 2)["ok"])

    def test_section_and_missing_rays(self):
        def probe(radius, *limits):
            args = [sys.executable, RUNNER, "--require-pass", WORK / "section_probe.py", "--",
                    "--object", "Cube", "--center", "0", "0", "--radii", ".1", ".2", radius,
                    "--angles", "0", "90", *limits]
            result = subprocess.run(args, text=True, capture_output=True)
            self.assertIn(result.returncode, (0, 3), result.stderr + result.stdout)
            return result.returncode, json.loads(result.stdout)

        self.assertEqual(probe(".3", "--max-bulge", "0")[0], 0)
        self.assertEqual(probe(".3")[0], 3)
        code, data = probe("2", "--max-turn-deg", "30")
        self.assertEqual(code, 3)
        self.assertEqual(data["missing_deg"], [0, 90])


if __name__ == "__main__":
    unittest.main()

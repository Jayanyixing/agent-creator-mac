"""Board PSD audit: flattened files and leftover generative layers fail; tidy layered files pass."""
import json
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "skills/agent-creator-mac/scripts/psd_audit.py"


@unittest.skipUnless(find_spec("psd_tools") is not None, "requires requirements-psd-audit.txt")
class PsdAuditTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def build(self, name, groups):
        from PIL import Image
        from psd_tools import PSDImage
        from psd_tools.api.layers import Group, PixelLayer

        psd = PSDImage.new("RGB", (200, 300))
        for group_name, layer_names in groups.items():
            group = Group.new(psd, name=group_name)
            for layer_name in layer_names:
                layer = PixelLayer.frompil(Image.new("RGBA", (20, 20), (200, 40, 40, 255)), group, "x")
                layer.name = layer_name
        path = self.root / name
        psd.save(path, encoding="utf-8")
        return path

    def audit(self, path):
        result = subprocess.run([sys.executable, str(CLI), "--json", str(path)],
                                capture_output=True, text=True)
        return result.returncode, json.loads(result.stdout)

    def test_flattened_psd_fails(self):
        from PIL import Image
        from psd_tools import PSDImage

        path = self.root / "展板_拼合.psd"
        PSDImage.frompil(Image.new("RGB", (200, 300), "white")).save(path)
        code, report = self.audit(path)
        self.assertEqual(code, 1)
        self.assertTrue(any("拼合" in m for m in report["fail"]))

    def test_generative_and_default_names_are_flagged(self):
        path = self.build("展板_v01.psd", {
            "00 参考线与网格": ["栏网格-12栏", "基线"],
            "01 标题区": ["标题底色", "图层 2"],
            "02 主效果图": ["Generative Fill", "鸟瞰-夜景"],
            "03 分析图": ["区位-卫星底图", "流线-人行-红"],
        })
        code, report = self.audit(path)
        self.assertEqual(code, 1)
        self.assertTrue(any("02 主效果图/Generative Fill" in m for m in report["fail"]))
        self.assertTrue(any("01 标题区/图层 2" in m for m in report["warn"]))
        self.assertEqual(report["counts"]["groups"], 4)
        self.assertEqual(report["counts"]["layers"], 8)


if __name__ == "__main__":
    unittest.main()

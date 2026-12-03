"""Optional integration with the pinned PDF extra, using synthetic two-page prints."""
import json
import subprocess
import sys
import tempfile
import unittest
from importlib import metadata
from importlib.util import find_spec
from pathlib import Path

try:
    overlay_installed = (metadata.version("omnicad-skill") == "1.3.0"
                         and find_spec("pypdf") is not None and find_spec("PIL") is not None)
except metadata.PackageNotFoundError:
    overlay_installed = False


@unittest.skipUnless(overlay_installed, "requires requirements-pdf-overlay.txt")
class OverlayTest(unittest.TestCase):
    def test_page_selection_geometry_changes_and_lineweight_limit(self):
        from pypdf import PdfWriter
        from pypdf.generic import DecodedStreamObject, NameObject

        def plot(path, width, x):
            writer = PdfWriter()
            writer.add_blank_page(width=200, height=200)
            page = writer.add_blank_page(width=200, height=200)
            content = DecodedStreamObject()
            content.set_data(f"{width} w {x} 30 m 120 30 l S".encode("ascii"))
            page[NameObject("/Contents")] = writer._add_object(content)
            writer.write(path)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reference = root / "改前.pdf"
            generated = root / "改后.pdf"
            plot(reference, 1, 20)
            controls = root / "controls.json"
            points = [[0, 0], [100, 0], [0, 100]]
            controls.write_text(json.dumps({"reference": points, "generated": points, "tolerance_pt": 0.1}))
            for name, width, x, differences in [("位置", 1, 25, 1), ("线宽", 4, 20, 0)]:
                with self.subTest(name=name):
                    plot(generated, width, x)
                    output = root / name
                    result = subprocess.run([sys.executable, "-m", "omnicad", "pdf-compare",
                                             str(reference), str(generated), str(controls), str(output),
                                             "--reference-page", "2", "--generated-page", "2"],
                                            capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    report = json.loads((output / "differences.json").read_bytes())
                    self.assertTrue(report["review_required"])
                    self.assertFalse(report["drawing_accepted"])
                    self.assertEqual(len(report["geometry"]["missing"]), differences)
                    self.assertEqual(len(report["geometry"]["extra"]), differences)
                    self.assertTrue((output / "overlay.png").read_bytes().startswith(b"\x89PNG"))

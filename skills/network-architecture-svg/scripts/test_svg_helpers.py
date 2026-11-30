"""Regression checks for portable drawing sources and rendered SVG text checks."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from check_svg import check


class PortableDrawingTest(unittest.TestCase):
    def test_copied_source_uses_fonts_bundled_beside_it(self):
        skill = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result"
            output.mkdir()
            script = output / "draw_cnn_attention_example.py"
            shutil.copy2(skill / "scripts" / script.name, script)
            shutil.copytree(skill / "assets/fonts/arimo", output / "assets/fonts/arimo")
            for view in ("overview", "attention"):
                with self.subTest(view=view):
                    svg = output / (view + ".svg")
                    run = subprocess.run([sys.executable, str(script), "--view", view,
                                          "--output", str(svg)], cwd=directory,
                                         capture_output=True, text=True)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    root = ET.parse(svg).getroot()
                    self.assertIn("data:font/ttf;base64,", svg.read_text())
                    self.assertIsNotNone(root.find("{http://www.w3.org/2000/svg}metadata"))


class RenderedTextTest(unittest.TestCase):
    def inspect(self, content):
        with tempfile.TemporaryDirectory() as directory:
            svg = Path(directory) / "fixture.svg"
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" '
                           'xmlns:xlink="http://www.w3.org/1999/xlink" '
                           'width="200" height="100" viewBox="0 0 200 100">'
                           + content + '</svg>')
            return check(svg)

    def test_reused_text_overlap_is_detected(self):
        result, code = self.inspect('<defs><text id="label" y="20">SAME</text></defs>'
                                    '<use href="#label" x="20" y="20"/>'
                                    '<use xlink:href="#label" x="20" y="20"/>')
        self.assertEqual(code, 1)
        self.assertEqual(result["text_count"], 2)
        self.assertEqual(result["text_overlaps"], [["SAME", "SAME"]])

    def test_reused_text_outside_canvas_is_detected(self):
        result, code = self.inspect('<defs><text id="label" y="20">OUTSIDE</text></defs>'
                                    '<use href="#label" x="180" y="20"/>')
        self.assertEqual(code, 1)
        self.assertEqual(len(result["text_outside_canvas"]), 1)

    def test_reused_text_transforms_and_unused_definitions_are_respected(self):
        result, code = self.inspect('<defs><text id="label" y="20">OK</text>'
                                    '<text x="999" y="999">UNUSED</text></defs>'
                                    '<g transform="translate(10 10)"><use href="#label"/></g>'
                                    '<use href="#label" transform="translate(100 50)"/>')
        self.assertEqual(code, 0)
        self.assertEqual(result["text_count"], 2)

    def test_complex_reused_text_reports_unsupported_instead_of_passing(self):
        for target in ('<g id="group"><text y="20">ONE</text><text y="20">TWO</text></g>',
                       '<symbol id="group"><text y="20">ONE</text></symbol>',
                       '<g id="group"><use href="#label"/></g><text id="label" y="20">ONE</text>'):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "text|Text"):
                self.inspect('<defs>' + target + '</defs><use href="#group"/>')

    def test_unresolved_references_do_not_silently_pass(self):
        for reference in ('#missing', 'other.svg#label'):
            with self.subTest(reference=reference), self.assertRaises(ValueError):
                self.inspect('<use href="' + reference + '"/>')

    def test_reused_text_visibility_overrides_report_unsupported(self):
        for text_attrs, use_attrs, content in (
            ('visibility="hidden"', '', 'HIDDEN'),
            ('visibility="visible"', 'visibility="hidden"', 'SHOWN'),
            ('', '', '<tspan visibility="hidden">HIDDEN</tspan>'),
            ('', '', '<a visibility="hidden">HIDDEN</a>'),
        ):
            with self.subTest(text_attrs=text_attrs, use_attrs=use_attrs, content=content):
                with self.assertRaisesRegex(ValueError, "visibility"):
                    self.inspect('<defs><text id="label" y="20" ' + text_attrs + '>'
                                 + content + '</text></defs><use href="#label" '
                                 + use_attrs + '/>')

    def test_nested_reference_inside_reused_text_reports_unsupported(self):
        with self.assertRaisesRegex(ValueError, "text|Text"):
            self.inspect('<defs><text id="label" y="20">NESTED'
                         '<use href="#label"/></text></defs><use href="#label"/>')


if __name__ == "__main__":
    unittest.main()

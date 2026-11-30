"""Run with a Python environment containing Matplotlib, NumPy and Pillow."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from PIL import Image
from plot_results import render


class ChartStyleTest(unittest.TestCase):
    def setUp(self):
        self.spec = {
            "kind": "bar", "title": "성공률 비교", "unit": "%", "decimals": 1,
            "x": ["Task A", "Task B"], "show_footer": False,
            "series": [{"name": "seed 0", "values": [70, 100]},
                       {"name": "seed 1", "values": [82.5, 0]}],
        }

    def test_handoff_style_and_editable_svg(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = render(self.spec, Path(directory) / "chart")
            with Image.open(paths["png"]) as image:
                self.assertEqual(image.size, (4096, 2376))
            root = ET.parse(paths["svg"]).getroot()
            texts = [node.text for node in root.iter("{http://www.w3.org/2000/svg}text")]
            self.assertIn("성공률 비교", texts)
            self.assertIn("100%", texts)
            self.assertIn("82.5%", texts)
            svg = Path(paths["svg"]).read_text()
            self.assertIn("#a6afbc", svg)
            self.assertIn("#497fad", svg)
            self.assertNotIn("<pattern", svg)
            self.assertEqual(json.loads(Path(paths["json"]).read_text()), self.spec)

    def test_percentage_out_of_range_is_rejected(self):
        spec = copy.deepcopy(self.spec)
        spec["series"][0]["values"][0] = 101
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                render(spec, Path(directory) / "invalid")
            self.assertFalse(list(Path(directory).iterdir()))

    def test_display_values_preserve_precision_and_reject_wrong_values(self):
        spec = copy.deepcopy(self.spec)
        spec["series"][0]["display_values"] = ["70%", "100%"]
        spec["series"][1]["display_values"] = ["82.50%", "0%"]
        with tempfile.TemporaryDirectory() as directory:
            paths = render(spec, Path(directory) / "exact")
            root = ET.parse(paths["svg"]).getroot()
            texts = [node.text for node in root.iter("{http://www.w3.org/2000/svg}text")]
            self.assertIn("82.50%", texts)
            spec["series"][1]["display_values"][0] = "83%"
            with self.assertRaises(ValueError):
                render(spec, Path(directory) / "wrong")

    def test_highlight_is_only_added_when_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = render(self.spec, Path(directory) / "plain")
            self.assertNotIn("opacity: 0.065", Path(paths["svg"]).read_text())
            spec = copy.deepcopy(self.spec)
            spec["highlight"] = {"category": "Task A", "label": "지정 조건"}
            paths = render(spec, Path(directory) / "highlighted")
            svg = Path(paths["svg"]).read_text()
            self.assertIn("opacity: 0.065", svg)
            self.assertIn("지정 조건", svg)

    def test_highlight_label_can_be_placed_above_high_value_labels(self):
        spec = copy.deepcopy(self.spec)
        spec["highlight"] = {"category": "Task B", "label": "최고 성공률", "label_y": 116}
        with tempfile.TemporaryDirectory() as directory:
            paths = render(spec, Path(directory) / "high-values")
            texts = list(ET.parse(paths["svg"]).getroot().iter("{http://www.w3.org/2000/svg}text"))
            highlight = next(node for node in texts if node.text == "최고 성공률")
            highest = next(node for node in texts if node.text == "100.0%")
            self.assertLess(float(highlight.get("y")), float(highest.get("y")) - 20)

    def test_hidden_footer_reclaims_space_and_keeps_axis_labels_visible(self):
        spec = copy.deepcopy(self.spec)
        spec.update(xlabel="태스크", source="검증용 데이터", note="평가 조건")
        rendered = {}
        with tempfile.TemporaryDirectory() as directory:
            for visible in (True, False):
                spec["show_footer"] = visible
                paths = render(spec, Path(directory) / str(visible))
                with Image.open(paths["png"]) as image:
                    self.assertEqual(image.size, (4096, 2376))
                root = ET.parse(paths["svg"]).getroot()
                rendered[visible] = {
                    node.text: float(node.get("y"))
                    for node in root.iter("{http://www.w3.org/2000/svg}text")
                }
            shown, hidden = rendered[True], rendered[False]
            self.assertIn("출처: 검증용 데이터", shown)
            self.assertIn("평가 조건", shown)
            self.assertNotIn("출처: 검증용 데이터", hidden)
            self.assertNotIn("평가 조건", hidden)
            self.assertGreater(hidden["0%"], shown["0%"] + 50)
            self.assertAlmostEqual(hidden["100%"], shown["100%"])
            self.assertGreater(hidden["태스크"], hidden["Task A"] + 20)
            self.assertLess(hidden["태스크"], 855.36 - 10)

    def test_other_units_and_requested_chart_types_remain_supported(self):
        for kind in ("bar", "line", "scatter"):
            spec = copy.deepcopy(self.spec)
            spec.update(kind=kind, unit=" m", x=[1, 2], show_values=False)
            spec["series"][0]["values"] = [-5, None]
            spec["series"][1]["values"] = [120, 2]
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as directory:
                paths = render(spec, Path(directory) / "chart")
                self.assertTrue(Path(paths["png"]).is_file())

    def test_general_unit_highlight_stays_inside_canvas_across_scales(self):
        for values in ([1, 2], [1000, 2000], [-2, -1]):
            spec = copy.deepcopy(self.spec)
            spec.update(unit=" s", show_values=False)
            spec["series"] = [{"name": "run", "values": values}]
            spec["highlight"] = {"category": "Task A", "label": "추천 설정"}
            with self.subTest(values=values), tempfile.TemporaryDirectory() as directory:
                paths = render(spec, Path(directory) / "highlight")
                root = ET.parse(paths["svg"]).getroot()
                label = next(node for node in root.iter("{http://www.w3.org/2000/svg}text")
                             if node.text == "추천 설정")
                self.assertGreater(float(label.get("y")), 0)
                self.assertLess(float(label.get("y")), float(root.get("height").removesuffix("pt")))

    def test_unicode_minus_display_is_preserved_and_checked_against_value(self):
        spec = copy.deepcopy(self.spec)
        spec.update(unit=" s")
        spec["series"] = [{"name": "run", "values": [-5, 2], "display_values": ["−5 s", "2 s"]}]
        with tempfile.TemporaryDirectory() as directory:
            paths = render(spec, Path(directory) / "minus")
            texts = [node.text for node in ET.parse(paths["svg"]).getroot().iter("{http://www.w3.org/2000/svg}text")]
            self.assertIn("−5 s", texts)
            spec["series"][0]["display_values"][0] = "−6 s"
            with self.assertRaises(ValueError):
                render(spec, Path(directory) / "wrong-minus")


if __name__ == "__main__":
    unittest.main()

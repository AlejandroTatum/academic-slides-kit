"""Check the editable slope example against its visible data, without a browser."""

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


class ChartSlopeTests(unittest.TestCase):
    def test_endpoints_and_headline_share_one_scale(self):
        html = (Path(__file__).parents[1] / "components/chart-slope.html").read_text()
        slide = ET.fromstring(html[html.index("<section"):])
        svg = slide.find("figure/svg")
        moments = svg.findall("text")
        self.assertEqual([m.text for m in moments], ["Antes", "Después"])
        changes = {}
        highlighted = []
        for series in svg.findall("g"):
            line = series.find("line")
            start, end = series.findall("text")
            first, last = series.findall("circle")
            values = []
            for i, (label, dot, moment) in enumerate(zip((start, end), (first, last), moments), 1):
                name, value, unit = label.text.split()
                self.assertEqual(unit, "ms")
                self.assertIn(name, svg.get("aria-label"))
                x, y = moment.get("x"), str(500 - 4 * int(value))
                self.assertEqual((line.get(f"x{i}"), line.get(f"y{i}")), (x, y))
                self.assertEqual((dot.get("cx"), dot.get("cy")), (x, y))
                self.assertEqual(label.get("y"), y)
                values.append(int(value))
            self.assertEqual(start.text.split()[0], name)
            changes[name] = values[0] - values[1]
            if "hi" in series.get("class", "").split():
                highlighted.append(name)
        self.assertEqual(len(changes), 3)
        winner = max(changes, key=changes.get)
        self.assertEqual(highlighted, [winner])
        self.assertEqual(slide.findtext("h1"), f"{winner} tarda {changes[winner]} ms menos")

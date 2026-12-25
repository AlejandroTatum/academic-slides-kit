"""Check the editable TCP sequence and its CSS-only focus contract."""

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


class TraceStepsTests(unittest.TestCase):
    def setUp(self):
        source = (Path(__file__).parents[1] / "components/trace-steps.html").read_text()
        self.css = source.split("<style>")[1].split("</style>")[0]
        self.slide = ET.fromstring(source[source.index("<section"):])
        self.steps = self.slide.findall(".//ol/li")

    def test_loss_retry_and_ack_follow_the_two_lanes(self):
        self.assertEqual(len(self.steps), 3)
        for step, label in zip(self.steps, ["Se pierde", "Retransmisión", "Confirmación"]):
            self.assertIn(label, ''.join(step.itertext()))
            self.assertEqual(step.get("tabindex"), "0")
            self.assertEqual(step.find("svg").get("aria-hidden"), "true")
        lost, retry, ack = [step.find("svg/line") for step in self.steps]
        sender, receiver = int(retry.get("x1")), int(retry.get("x2"))
        self.assertEqual(int(lost.get("x1")), sender)
        self.assertLess(sender, int(lost.get("x2")))
        self.assertLess(int(lost.get("x2")), receiver)
        self.assertEqual((int(ack.get("x1")), int(ack.get("x2"))), (receiver, sender))

    def test_timeout_repeats_the_missing_bytes_and_ack_names_the_next_byte(self):
        times = [step.findtext('span/small') for step in self.steps]
        self.assertEqual(times, ['0 ms', '1000 ms · Vence el plazo', '1100 ms'])
        labels = [step.findtext('span/b') for step in self.steps]
        self.assertEqual(labels, ['Bytes 1000–1499', 'Bytes 1000–1499', 'ACK 1500'])
        self.assertIn('Confirmación acumulativa', ''.join(self.steps[2].itertext()))

    def test_only_focused_screen_step_animates(self):
        static, motion = self.css.split("@media screen and (prefers-reduced-motion: no-preference)")
        self.assertNotIn("animation:", static)
        self.assertNotIn("stroke-dashoffset:", static)
        self.assertIn(":focus-visible", static)
        self.assertRegex(motion, r"body:not\(\.print\) \.slide\.active \.trace-steps li:focus line\s*\{[^}]*animation:")

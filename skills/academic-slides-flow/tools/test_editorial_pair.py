"""The scheduling bookends must work separately and describe the same example."""
import re
from pathlib import Path
from xml.etree import ElementTree as ET


COMPONENTS = Path(__file__).resolve().parents[1] / "components"


def illustration(name):
    source = (COMPONENTS / f"{name}.html").read_text(encoding="utf-8")
    return ET.fromstring(re.search(r"<svg\b.*?</svg>", source, re.S)[0])


def test_illustrations_are_self_contained_and_can_share_a_deck():
    seen = set()
    for name in ("editorial-cover", "visual-close"):
        svg = illustration(name)
        local = {node.get("id") for node in svg.iter() if "id" in node.attrib}
        assert seen.isdisjoint(local)
        seen.update(local)
        for use in svg.iter("use"):
            assert use.get("href") in {f"#{identifier}" for identifier in local}


def test_first_turn_and_common_finish_are_available_without_motion():
    svg = illustration("visual-close")
    labels = " ".join("".join(label.itertext()) for label in svg.iter("text"))
    a, b, c = 6, 2, 2
    quantum = 2
    fcfs = a + b
    rr = min(a, quantum) + min(b, quantum)
    finish = a + b + c
    for value in (fcfs, rr, finish):
        assert f"{value} ms" in labels
    description = svg.attrib["aria-label"]
    assert f"{fcfs} ms con FCFS" in description
    assert f"{rr} ms con round robin de {quantum} ms" in description
    assert f"{finish} ms" in description
    close = (COMPONENTS / "visual-close.html").read_text(encoding="utf-8")
    assert f"C empieza {fcfs - rr} ms antes" in close

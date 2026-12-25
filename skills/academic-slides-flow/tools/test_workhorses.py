#!/usr/bin/env python3
"""Workhorse slides (big-number, icon-row, flow-steps): every deck theme is rendered headless with the three demos
and with markup already used in decks (no drawing parts), and the settled layout is measured."""

import html
import json
import re
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from build_catalog import SLIDE, STYLE, deck_themes
from test_whole_words import BROWSER, REPORT, SKILL

PLANO = ("plano-lavanda", "plano-durazno", "plano-menta")
COMPONENTS = ("big-number", "icon-row", "flow-steps")
DOTS = "".join(f'<li><span class="dot">{n}</span>{label}<p class="desc">{desc}</p></li>' for n, label, desc in (
    (1, "Nuevo", "Se crea el proceso"), (2, "Listo", "Espera turno de CPU"), (3, "Ejecución", "Usa la CPU")))
ICONS = "".join(f'<li><svg class="icon"><use href="#i-{icon}"/></svg>{label}<p class="desc">{desc}</p></li>' for icon, label, desc in (
    ("log-in", "Quién entra", "El próximo proceso en la CPU"), ("clock", "Cuánto dura", "El turno o quantum"), ("users", "Quién espera", "La cola de listos")))
# Markup already used in decks, and the return path on the numbered steps (last li: both ends of the row).
OLDER = f"""
<section class="slide center" id="old-number">
  <p class="kicker">02 · Dato</p>
  <div class="big-number"><span class="num">10–100 ms</span><p class="cap">quantum típico en Round Robin</p></div>
  <p class="lead">Muy corto: muchos cambios · muy largo: poca respuesta</p>
</section>
<section class="slide" id="old-icons">
  <p class="kicker">01 · Idea</p><h1 class="title sm">¿Qué decide el planificador?</h1><ul class="icon-row">{ICONS}</ul>
</section>
<section class="slide split" id="old-steps">
  <p class="kicker">03 · Proceso</p><h1 class="title sm">Ciclo de un proceso</h1><ol class="flow-steps">{DOTS}</ol>
</section>
<section class="slide" id="old-dots-back">
  <p class="kicker">03 · Proceso</p><h1 class="title sm">Ciclo de un proceso</h1>
  <ol class="flow-steps">{DOTS[:-len("</li>")]}<span class="back" style="--back: 2">Vuelve a empezar</span></li></ol>
</section>
"""

MEASURE = """
<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  const box = (el) => el.getBoundingClientRect(), mid = (el) => (box(el).left + box(el).right) / 2;
  const zoom = (el) => parseFloat(el.closest(".fit")?.style.zoom || 1);
  const out = { lines: {}, faint: [], back: {}, scale: [], scene: [] };
  document.querySelectorAll(".big-number .num").forEach((num) => {
    const range = document.createRange(); range.selectNodeContents(num);
    const rects = [...range.getClientRects()].filter((r) => r.width > 1);
    // One line: glyph boxes of two lines overlap (line-height .9), so compare where each piece ends.
    out.lines[num.closest(".slide").id] = rects.every((r) => Math.abs(r.bottom - rects[0].bottom) < rects[0].height / 2);
  });
  document.querySelectorAll(".slide :is(.big-number, .icon-row, .icon-scene, .flow-steps)").forEach((root) => {
    const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let node; (node = walk.nextNode());) {
      const size = parseFloat(getComputedStyle(node.parentElement).fontSize) * zoom(root);
      if (node.data.trim() && size < 28) out.faint.push(`${root.closest(".slide").id} ${node.data.trim()} ${size.toFixed(1)}`);
    }
  });
  document.querySelectorAll(".flow-steps .back").forEach((back) => {
    const step = back.closest("li"), steps = [...step.parentElement.children];
    const target = steps[steps.indexOf(step) - parseInt(back.style.getPropertyValue("--back") || 1)];
    const line = getComputedStyle(back, "::before"), head = getComputedStyle(back, "::after");
    out.back[back.closest(".slide").id] = { start: box(back).right - mid(step), end: box(back).left - mid(target),
      above: box(step).top - box(back).bottom, line: parseFloat(line.borderTopWidth), head: head.content !== "none" && parseFloat(head.width) > 0 };
  });
  document.querySelectorAll(".big-number .scale").forEach((scale) => {
    const max = parseFloat(getComputedStyle(scale).getPropertyValue("--max")), r = box(scale);
    scale.querySelectorAll(".span").forEach((span) => {
      const at = (name) => r.left + r.width * parseFloat(span.style.getPropertyValue(name)) / max;
      out.scale.push(Math.max(Math.abs(box(span).left - at("--from")), Math.abs(box(span).right - at("--to"))));
    });
  });
  document.querySelectorAll(".icon-scene").forEach((scene) => {
    const parts = [...scene.querySelectorAll("svg > [data-part]")], items = [...scene.querySelectorAll(".icon-row > li")];
    out.scene = items.map((li, i) => parts[i] ? Math.abs(mid(parts[i]) - mid(li)) / zoom(li) : 999);
  });
  // The display face, and the pseudo-elements a theme draws its own process with.
  out.faces = [...document.querySelectorAll(".slide > .title, .big-number .num")].map((el) => { const cs = getComputedStyle(el); return [cs.fontFamily.split(",")[0], cs.fontStyle, cs.fontWeight].join(" "); });
  out.process = [...document.querySelectorAll("#ciclo .flow-steps > li")].map((li) => {
    const [before, after] = ["::before", "::after"].map((name) => { const cs = getComputedStyle(li, name);
      return { shown: cs.content !== "none", width: parseFloat(cs.width), border: parseFloat(cs.borderTopWidth), radius: cs.borderTopLeftRadius, clip: cs.clipPath }; });
    return { width: li.offsetWidth, before, after };
  });
  const pre = document.createElement("pre");
  pre.id = "workhorses-report";
  pre.textContent = JSON.stringify(out);
  document.body.append(pre);
}, 50)));
</script>"""


def render(theme: str) -> tuple[dict, dict]:
    sources = [(SKILL / "components" / f"{name}.html").read_text(encoding="utf-8") for name in COMPONENTS]
    slides = "\n".join(SLIDE.search(text).group(0) for text in sources) + OLDER
    sprite = re.search(r"<svg .*?</svg>", (SKILL / "components" / "icon-sprite.html").read_text(encoding="utf-8"), re.S).group(0)
    page = (SKILL / "shells" / "deck.html").read_text(encoding="utf-8")
    page = re.sub(r"\.\./themes/(?!deck-base)[\w-]+\.css", f"../themes/{theme}.css", page, count=1)
    page = page.replace("</head>", "\n".join(s for text in sources for s in STYLE.findall(text)) + "\n</head>", 1)
    page = re.sub(r'<div id="stage">.*?<div id="notes"></div>',
                  lambda _: '<div id="stage">' + slides.replace('class="slide', 'class="slide active', 1) + '<div id="notes"></div>' + sprite,
                  page, count=1, flags=re.S)
    page = page.replace("</body>", REPORT + MEASURE + "</body>", 1)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ("themes", "assets"):
            (root / name).symlink_to(SKILL / name, target_is_directory=True)
        deck = root / "deck" / "index.html"
        deck.parent.mkdir()
        deck.write_text(page, encoding="utf-8")
        proc = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", f"--user-data-dir={root / 'profile'}", "--window-size=1920,1080",
                               "--virtual-time-budget=6000", "--dump-dom", deck.as_uri() + "?print"],
                              text=True, capture_output=True, check=False, timeout=90)
    found = [re.search(rf'<pre id="{name}-report">(.*?)</pre>', proc.stdout, re.S) for name in ("words", "workhorses")]
    if not all(found):
        raise AssertionError(f"{theme}: no report ({BROWSER} exit {proc.returncode})\n{proc.stderr[-2000:]}")
    return tuple(json.loads(html.unescape(match.group(1))) for match in found)


@unittest.skipUnless(BROWSER, "needs a headless Chromium")
class Workhorses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        themes = deck_themes()
        with ThreadPoolExecutor(4) as pool:
            cls.reports = dict(zip(themes, pool.map(render, themes)))

    def assert_none(self, found):
        self.assertEqual(len(self.reports), 12)
        self.assertFalse(found, "\n" + "\n".join(found))

    def layout(self, key):
        return [f"{theme} #{sid}: {item[key]}" for theme, (words, _) in self.reports.items() for sid, item in words.items() if item[key]]

    def test_content_ends_inside_the_slide_padding(self):
        self.assert_none(self.layout("outside"))

    def test_text_does_not_overlap_text(self):
        self.assert_none(self.layout("overlap"))

    def test_no_word_spans_two_lines(self):
        self.assert_none(self.layout("split"))

    def test_slides_are_fitted_and_not_tiny(self):
        self.assert_none(self.layout("tiny") + [f"{t} #{s}" for t, (words, _) in self.reports.items() for s, item in words.items() if not item["fit"]])

    def test_text_is_at_least_28_px_after_the_fit_zoom(self):
        self.assert_none([f"{t}: {r['faint']}" for t, (_, r) in self.reports.items() if r["faint"]])

    def test_the_number_stays_on_one_line(self):
        self.assert_none([f"{t}: {r['lines']}" for t, (_, r) in self.reports.items() if set(r["lines"]) != {"dato", "old-number"} or not all(r["lines"].values())])

    def test_the_scale_marks_two_spans_at_their_values(self):
        self.assert_none([f"{t}: {r['scale']}" for t, (_, r) in self.reports.items() if len(r["scale"]) < 2 or max(r["scale"]) > 2])

    def test_each_caption_stands_under_its_part_of_the_scene(self):
        self.assert_none([f"{t}: {r['scene']}" for t, (_, r) in self.reports.items() if len(r["scene"]) != 3 or max(r["scene"]) > 12])

    def test_the_return_path_joins_the_two_steps_it_names(self):
        found = []
        for theme, (_, report) in self.reports.items():
            if set(report["back"]) != {"ciclo", "old-dots-back"}:
                found.append(f"{theme}: return paths {sorted(report['back'])}")
            for sid, b in report["back"].items():
                if max(abs(b["start"]), abs(b["end"])) > 8 or not 0 <= b["above"] < 40 or b["line"] < 4 or not b["head"]:
                    found.append(f"{theme} #{sid}: {b}")
        self.assert_none(found)

    def test_deportivo_sets_titles_and_numbers_in_one_face(self):
        self.assertEqual(set(self.reports["deportivo"][1]["faces"]), {"Barlow italic 800"})

    def test_metro_joins_the_stations_with_one_line(self):
        steps = self.reports["metro-deck"][1]["process"]
        for step in steps:
            self.assertTrue(step["before"]["shown"] and step["before"]["border"] >= 10 and step["before"]["radius"] == "50%", step)
        for step in steps[:-1]:  # 96: the gap of the row
            self.assertAlmostEqual(step["after"]["width"], step["width"] + 96, delta=2)

    def test_pop_draws_each_step_in_a_comic_panel(self):
        for step in self.reports["pop"][1]["process"]:
            self.assertTrue(step["before"]["shown"] and step["before"]["border"] >= 6 and step["before"]["width"] >= step["width"], step)

    def test_plano_themes_chain_one_dimension_line_under_the_steps(self):
        for theme in PLANO:
            for step in self.reports[theme][1]["process"]:
                self.assertTrue(step["before"]["shown"] and step["before"]["clip"].startswith("polygon"), f"{theme}: {step}")
                self.assertAlmostEqual(step["before"]["width"], step["width"] + 96, delta=8, msg=theme)

    def test_plano_themes_share_their_compositions(self):
        blocks = [re.search(r"/\* Dimensioned process.*", (SKILL / "themes" / f"{theme}.css").read_text(encoding="utf-8"), re.S) for theme in PLANO]
        self.assertTrue(all(blocks))
        self.assertEqual(len({block.group(0) for block in blocks}), 1)


if __name__ == "__main__":
    unittest.main()

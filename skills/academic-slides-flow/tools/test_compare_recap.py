#!/usr/bin/env python3
"""deck-compare draws the same criterion on both sides and recap closes with Pingo: every deck theme is rendered
headless with both demos and with the markup older decks already use, and the settled layout is measured."""

import html
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from build_catalog import SLIDE, STYLE, deck_themes

SKILL = Path(__file__).resolve().parent.parent
BROWSER = next((b for b in ("brave", "chromium", "google-chrome-stable", "google-chrome") if shutil.which(b)), None)

# Markup already used in decks: no drawing, no .claim, no full-size character.
IDEAS = """<ol class="recap">
    <li><span class="dot">1</span>El planificador reparte la CPU entre procesos</li>
    <li><span class="dot">2</span>El quantum define cuánto dura cada turno</li>
    <li><span class="dot">3</span>Cada proceso cambia de estado</li>
  </ol>"""
OLDER = f"""
<section class="slide deck-compare" id="old-compare">
  <p class="kicker">Ejemplo ilustrativo · Biblioteca</p>
  <h1 class="title sm">Una obra puede tener varios ejemplares</h1>
  <p class="compare-criterion">Criterio: ¿qué identifica?</p>
  <div class="compare-pair">
    <div class="compare-side"><h2>Obra</h2>
      <p class="compare-trait">Título y autor</p>
      <p class="compare-trait" data-mark="no">Se presta</p></div>
    <div class="compare-side"><h2>Ejemplar</h2>
      <p class="compare-trait">Código de inventario</p>
      <p class="compare-trait" data-mark="yes">Se presta</p></div>
  </div>
  <p class="compare-takeaway">El préstamo registra el ejemplar.</p>
</section>
<section class="slide split rev" id="old-recap-split"><p class="kicker">Cierre</p><h1 class="title sm">Para llevarse</h1>{IDEAS}</section>
<section class="slide" id="old-recap-top"><p class="kicker">Cierre</p><h1 class="title sm">Para llevarse</h1>{IDEAS}</section>
"""

REPORT = """
<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  const out = {};
  const hit = (a, b) => Math.min(a.r, b.r) - Math.max(a.l, b.l) > 2 && Math.min(a.b, b.b) - Math.max(a.y, b.y) > 2;
  const box = (el) => { const b = el.getBoundingClientRect(); return { l: b.left, r: b.right, y: b.top, b: b.bottom }; };
  document.querySelectorAll(".slide").forEach((slide) => {
    const r = slide.getBoundingClientRect(), cs = getComputedStyle(slide), wrap = slide.querySelector(":scope > .fit");
    const right = r.width - parseFloat(cs.paddingRight), item = { split: [], outside: [], overlap: [], small: [], uneven: [] }, texts = [];
    const pingo = [...slide.querySelectorAll('use[href^="#m-pingo-"]')];
    item.pingos = pingo.length + slide.querySelectorAll(".pingo-signature").length;
    item.fullSize = pingo.map((el) => Math.round(el.getBoundingClientRect().height));
    const walk = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    for (let node; (node = walk.nextNode());) {
      const el = node.parentElement, text = node.data.trim();
      if (!text || el.closest(".notes, .foot, .mascot, title")) continue;
      const range = document.createRange(), svg = el.closest("svg");
      if (!svg) for (const m of node.data.matchAll(/[^\\s]+/g)) {
        range.setStart(node, m.index); range.setEnd(node, m.index + m[0].length);
        const tops = [...range.getClientRects()].filter((b) => b.width > 1).map((b) => b.top);
        if (tops.length && Math.max(...tops) - Math.min(...tops) > 8) item.split.push(m[0]);
      }
      // Size on the canvas: the CSS zoom of fit.js, or the scale of the drawing.
      const scale = svg ? svg.getBoundingClientRect().width / svg.viewBox.baseVal.width : el.currentCSSZoom || 1;
      const size = parseFloat(getComputedStyle(el).fontSize) * scale;
      if (!el.closest(".kicker") && size < 28) item.small.push(`${text} ${size.toFixed(1)}`);
      range.selectNodeContents(node);
      // Glyph boxes are taller than the ink: trim a fifth on each side before comparing.
      for (const b of range.getClientRects())
        texts.push({ el, t: text, l: b.left, r: b.right, y: b.top + b.height * .2, b: b.bottom - b.height * .2 });
    }
    // 4: tilted cards in cuaderno. fit.js accepts 8 px sideways when a word limits the width.
    slide.querySelectorAll(".fit, .fit *").forEach((el) => {
      const b = el.getBoundingClientRect();
      if (b.width && (b.right - r.left > right + 8 || b.bottom - r.top > 934))
        item.outside.push(`${el.tagName}.${el.getAttribute("class")} ${Math.round(b.right - r.left)},${Math.round(b.bottom - r.top)}`);
    });
    texts.forEach((a, i) => {
      texts.slice(i + 1).forEach((b) => { if (a.el !== b.el && hit(a, b)) item.overlap.push(`${a.t} / ${b.t}`); });
      pingo.forEach((p) => { if (hit(a, box(p))) item.overlap.push(`${a.t} / Pingo`); });
    });
    pingo.forEach((p) => { const b = box(p); if (b.r > r.right || b.b > r.bottom || (wrap && box(wrap).r > b.l)) item.outside.push("Pingo"); });
    slide.querySelectorAll(".mascot-say").forEach((el) => { if (el.scrollWidth > el.clientWidth) item.outside.push(`bubble: ${el.textContent}`); });
    // Two sides are comparable only if each part stands at the same height and the drawings share one scale.
    const sides = [...slide.querySelectorAll(".compare-side")].map((s) => [...s.querySelectorAll("h2, .compare-draw svg, .compare-trait")].map((el) => el.getBoundingClientRect()));
    if (sides.length) sides[0].forEach((a, i) => {
      const b = sides[1][i];
      if (!b || Math.abs(a.top + a.bottom - b.top - b.bottom) > 24 || (a.height > 200 && Math.abs(a.width - b.width) > 2)) item.uneven.push(i); // 12 px: opposite tilts in cuaderno
    });
    item.draws = slide.querySelectorAll(".compare-side > .compare-draw svg").length;
    item.tones = [...slide.querySelectorAll(".compare-side .tone")].map((el) => getComputedStyle(el).fill);
    item.claims = slide.querySelectorAll(".recap > li > .claim").length;
    item.faces = [...slide.querySelectorAll(":scope > .title, .recap .claim")].map((el) => { const c = getComputedStyle(el); return [c.fontFamily.split(",")[0], c.fontStyle, c.fontWeight].join(" "); });
    item.ideas = [...slide.querySelectorAll(".recap > li:has(.claim)")].map((li) => {
      const [before, after] = ["::before", "::after"].map((name) => { const c = getComputedStyle(li, name); return { shown: c.content !== "none", height: parseFloat(c.height), clip: c.clipPath }; });
      return { left: li.offsetLeft, top: li.offsetTop, width: li.offsetWidth, height: li.offsetHeight, border: parseFloat(getComputedStyle(li).borderTopWidth), before, after };
    });
    item.zoom = wrap ? parseFloat(wrap.style.zoom) : 0;
    out[slide.id] = item;
  });
  const pre = document.createElement("pre");
  pre.id = "layout-report";
  pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
}, 50)));
</script>
"""


def render(theme: str, query: str = "?print") -> dict:
    sources = [(SKILL / "components" / f"{name}.html").read_text(encoding="utf-8") for name in ("deck-compare", "recap", "mascot")]
    sprite = re.search(r'<svg [^>]*aria-hidden="true">.*?</svg>', (SKILL / "components/mascot-sprite.html").read_text(encoding="utf-8"), re.S).group(0)
    slides = "\n".join(SLIDE.search(text).group(0) for text in sources[:2]) + OLDER
    page = (SKILL / "shells" / "deck.html").read_text(encoding="utf-8").replace("<html ", '<html data-signature="pingo" ', 1)
    page = re.sub(r"\.\./themes/(?!deck-base)[\w-]+\.css", f"../themes/{theme}.css", page, count=1)
    page = page.replace("</head>", "\n".join(s for text in sources for s in STYLE.findall(text)) + "\n</head>", 1).replace("<body>", "<body>" + sprite, 1)
    page = re.sub(r'<div id="stage">.*?<div id="notes"></div>',
                  lambda _: '<div id="stage">' + slides.replace('class="slide', 'class="slide active', 1) + '<div id="notes"></div>',
                  page, count=1, flags=re.S)
    page = page.replace("</body>", REPORT + "</body>", 1)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ("themes", "assets"):
            (root / name).symlink_to(SKILL / name, target_is_directory=True)
        (root / "deck").mkdir()
        deck = root / "deck" / "index.html"
        deck.write_text(page, encoding="utf-8")
        proc = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", f"--user-data-dir={root / 'profile'}", "--window-size=1920,1080",
                               "--virtual-time-budget=6000", "--dump-dom", deck.as_uri() + query],
                              text=True, capture_output=True, check=False, timeout=60)
    match = re.search(r'<pre id="layout-report">(.*?)</pre>', proc.stdout, re.S)
    if not match:
        raise AssertionError(f"{theme}: no report ({BROWSER} exit {proc.returncode})\n{proc.stderr[-2000:]}")
    return json.loads(html.unescape(match.group(1)))


@unittest.skipUnless(BROWSER, "needs a headless Chromium")
class CompareAndRecap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        themes = deck_themes()
        with ThreadPoolExecutor(4) as pool:
            cls.reports = dict(zip(themes, pool.map(render, themes)))

    def assert_none(self, found):
        self.assertEqual(len(self.reports), 12)
        found = [f"{theme} #{sid}: {bad}" for theme, report in self.reports.items() for sid, item in report.items() if (bad := found(sid, item))]
        self.assertFalse(found, "\n" + "\n".join(found))

    def test_both_sides_draw_the_criterion(self):
        self.assert_none(lambda sid, item: sid == "comparacion" and item["draws"] != 2 and f"{item['draws']} drawings")

    def test_sides_keep_their_accents_on_screen(self):
        """assets/anim once wrote an inline --side on each item and erased the accents; print never showed it."""
        for theme in ("deportivo", "bauhaus"):
            printed, live = self.reports[theme]["comparacion"]["tones"], render(theme, "")["comparacion"]["tones"]
            self.assertNotIn("none", live, theme)
            self.assertEqual(live, printed, theme)

    def test_sides_are_aligned_part_by_part(self):
        self.assert_none(lambda sid, item: item["uneven"])

    def test_recap_states_three_claims_and_pingo_signs_once_at_full_size(self):
        self.assert_none(lambda sid, item: sid == "cierre" and (item["claims"] != 3 or item["pingos"] != 1 or min(item["fullSize"], default=0) < 380)
                         and f"{item['claims']} claims, {item['pingos']} Pingo, heights {item['fullSize']}")

    def test_every_other_slide_keeps_one_signature(self):
        self.assert_none(lambda sid, item: item["pingos"] != 1 and f"{item['pingos']} Pingo")

    def test_content_stays_inside_the_padding_and_clear_of_pingo(self):
        self.assert_none(lambda sid, item: item["outside"])

    def test_text_does_not_overlap_text_or_pingo(self):
        self.assert_none(lambda sid, item: item["overlap"])

    def test_no_word_spans_two_lines(self):
        self.assert_none(lambda sid, item: item["split"])

    def test_text_is_at_least_28_px_on_the_canvas(self):
        self.assert_none(lambda sid, item: item["small"])

    def test_content_is_not_shrunk_to_a_small_block(self):
        self.assert_none(lambda sid, item: item["zoom"] < .7 and f"zoom {item['zoom']}")

    def test_deportivo_sets_title_and_claims_in_one_face(self):
        self.assertEqual(set(self.reports["deportivo"]["cierre"]["faces"]), {"Barlow italic 800"})

    def test_metro_runs_one_line_through_the_three_claims(self):
        ideas = self.reports["metro-deck"]["cierre"]["ideas"]
        for idea in ideas[:-1]:
            self.assertTrue(idea["after"]["shown"], idea)
            self.assertAlmostEqual(idea["after"]["height"], idea["height"], delta=2)

    def test_pop_lays_the_claims_out_as_a_comic_page(self):
        first, second, third = self.reports["pop"]["cierre"]["ideas"]
        self.assertEqual(second["top"], third["top"])
        self.assertGreater(second["top"], first["top"] + first["height"])
        self.assertAlmostEqual(first["left"] + first["width"], third["left"] + third["width"], delta=2)
        self.assertGreaterEqual(min(idea["border"] for idea in (first, second, third)), 6)

    def test_plano_themes_dimension_each_claim(self):
        for theme in ("plano-lavanda", "plano-durazno", "plano-menta"):
            for idea in self.reports[theme]["cierre"]["ideas"]:
                self.assertTrue(idea["before"]["shown"] and idea["before"]["clip"].startswith("polygon"), f"{theme}: {idea}")
                self.assertAlmostEqual(idea["before"]["height"], idea["height"], delta=6, msg=theme)


if __name__ == "__main__":
    unittest.main()

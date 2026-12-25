#!/usr/bin/env python3
"""Whole-word contract of deck-case-map, pipeline-flow and stair-steps: every deck theme is rendered headless
with the three component demos and with older markup (no drawing parts), and the settled layout is measured."""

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
COMPONENTS = ("deck-case-map", "pipeline-flow", "stair-steps")

# Markup already used in decks: no drawing parts, the size variants and long words.
OLDER = """
<section class="slide deck-case-map" id="old-case">
  <p class="kicker">Caso</p>
  <h1 class="title sm">Un caso sin dibujos</h1>
  <div class="case-map">
    <div class="case-node"><p class="case-role">Persona</p><strong>Bibliotecaria</strong><p>Registra la devolución</p></div>
    <div class="case-link">registra</div>
    <div class="case-node"><p class="case-role">Registro</p><strong>Préstamo</strong><p>Fecha y plazo</p><span class="case-tag on">Implementado</span></div>
    <div class="case-link">vincula</div>
    <div class="case-node"><p class="case-role">Objeto</p><strong>Ejemplar</strong><p>Copia con código</p><span class="case-tag">Parcial</span></div>
  </div>
</section>
<section class="slide" id="old-gate">
  <p class="kicker">Errores</p>
  <h1 class="title sm">Cada filtro responde</h1>
  <ol class="pipeline-flow">
    <li class="stage gate k2"><span class="tag">Validación</span><span class="lbl">422</span><span class="desc">Faltan campos</span><span class="code">REQUEST_VALIDATION_FAILED</span></li>
    <li class="stage gate k3"><span class="tag">Permisos</span><span class="lbl">403</span><span class="desc">No es tu recurso</span><span class="code">RESOURCE_FORBIDDEN</span></li>
    <li class="stage gate pass"><span class="tag">Sale</span><span class="lbl">201</span><span class="desc">Creado</span></li>
  </ol>
</section>
<section class="slide" id="old-big">
  <p class="kicker">Cierre</p>
  <h1 class="title sm">Cuatro etapas</h1>
  <ol class="pipeline-flow big">
    <li class="stage k2"><span class="tag">Proponer</span><span class="lbl">Candidato</span><span class="desc">Fácil de generar</span></li>
    <li class="stage k2"><span class="tag">Sortear</span><span class="lbl">Azar</span><span class="desc">Entre 0 y 1</span></li>
    <li class="stage k3"><span class="tag">Comparar</span><span class="lbl">¿Bajo la curva?</span><span class="desc">Con la curva</span></li>
    <li class="stage k1 pass"><span class="tag">Decidir</span><span class="lbl">Guardar</span><span class="desc">o descartar</span></li>
  </ol>
</section>
<section class="slide" id="old-slim">
  <p class="kicker">Franja</p>
  <h1 class="title sm">Tres pasos cortos</h1>
  <ol class="pipeline-flow slim">
    <li class="stage k1"><span class="pin">1</span><span class="lbl">Petición</span></li>
    <li class="stage k2"><span class="pin">2</span><span class="lbl">Reglas</span></li>
    <li class="stage k3"><span class="pin">3</span><span class="lbl">Respuesta</span></li>
  </ol>
</section>
<section class="slide" id="old-stairs" data-dense>
  <p class="kicker">Método</p>
  <h1 class="title sm">Cinco pasos</h1>
  <ol class="stair-steps">
    <li style="--r: 0"><span class="n">1</span><span class="lbl">Constitución</span><span class="desc">Acuerdos</span></li>
    <li style="--r: 1"><span class="n">2</span><span class="lbl">Especificación</span><span class="desc">Qué y para quién</span></li>
    <li style="--r: 2"><span class="n">3</span><span class="lbl">Plan</span><span class="desc">Cómo se construye</span></li>
    <li style="--r: 3"><span class="n">4</span><span class="lbl">Tareas</span><span class="desc">Por historia</span></li>
    <li style="--r: 4"><span class="n">5</span><span class="lbl">Implementación</span><span class="desc">Con pruebas</span></li>
  </ol>
</section>
"""

REPORT = """
<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  const out = {};
  document.querySelectorAll(".slide").forEach((slide) => {
    const r = slide.getBoundingClientRect(), cs = getComputedStyle(slide);
    const right = r.width - parseFloat(cs.paddingRight), bottom = r.height - parseFloat(cs.paddingBottom);
    const item = { split: [], outside: [], overlap: [], small: [] }, texts = [];
    const walk = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    for (let node; (node = walk.nextNode());) {
      const el = node.parentElement;
      if (!node.data.trim() || el.closest(".notes, .foot")) continue;
      const range = document.createRange();
      if (!el.closest(".code, svg")) for (const m of node.data.matchAll(/[^\\s]+/g)) {
        range.setStart(node, m.index); range.setEnd(node, m.index + m[0].length);
        const tops = [...range.getClientRects()].filter((b) => b.width > 1).map((b) => b.top);
        if (tops.length && Math.max(...tops) - Math.min(...tops) > 8) item.split.push(m[0]);
      }
      if (el.closest(".fit") && !el.closest("svg") && parseFloat(getComputedStyle(el).fontSize) < 26) item.small.push(node.data.trim());
      range.selectNodeContents(node);
      // Glyph boxes are taller than the ink: trim a fifth on each side before comparing.
      for (const b of range.getClientRects())
        texts.push({ el, t: node.data.trim(), l: b.left, r: b.right, y: b.top + b.height * .2, b: b.bottom - b.height * .2 });
    }
    // The demos must end in the padding (4: tilted cards in cuaderno). When a long word limits the width,
    // fit.js itself accepts 8 px before the zoom, so the older markup gets that allowance sideways.
    const wrap = slide.querySelector(":scope > .fit");
    const side = slide.id.startsWith("old-") && wrap ? 8 * parseFloat(wrap.style.zoom) + 1 : 4;
    slide.querySelectorAll(".fit, .fit *").forEach((el) => {
      const b = el.getBoundingClientRect();
      if (b.width && (b.right - r.left > right + side || b.bottom - r.top > bottom + 4))
        item.outside.push(`${el.tagName}.${el.getAttribute("class")} ${Math.round(b.right - r.left)},${Math.round(b.bottom - r.top)}`);
    });
    texts.forEach((a, i) => texts.slice(i + 1).forEach((b) => {
      if (a.el !== b.el && Math.min(a.r, b.r) - Math.max(a.l, b.l) > 2 && Math.min(a.b, b.b) - Math.max(a.y, b.y) > 2) item.overlap.push(`${a.t} / ${b.t}`);
    }));
    // A drawing stands over its own card, and the slide must not collapse to a tiny block.
    const nodes = slide.querySelectorAll(".case-node");
    item.astray = [...slide.querySelectorAll(".case-art")].flatMap((art, i) => {
      const a = art.getBoundingClientRect(), n = nodes[i].getBoundingClientRect();
      return Math.abs(a.left + a.right - n.left - n.right) > 8 ? [i + 1] : [];
    });
    item.fit = !!wrap;
    item.tiny = !slide.id.startsWith("old-") && wrap && parseFloat(wrap.style.zoom) < .8 ? [wrap.style.zoom] : [];
    out[slide.id] = item;
  });
  const pre = document.createElement("pre");
  pre.id = "words-report";
  pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
}, 50)));
</script>
"""


def render(theme: str) -> dict:
    sources = [(SKILL / "components" / f"{name}.html").read_text(encoding="utf-8") for name in COMPONENTS]
    slides = "\n".join(SLIDE.search(text).group(0) for text in sources) + OLDER
    page = (SKILL / "shells" / "deck.html").read_text(encoding="utf-8")
    page = re.sub(r"\.\./themes/(?!deck-base)[\w-]+\.css", f"../themes/{theme}.css", page, count=1)
    page = page.replace("</head>", "\n".join(s for text in sources for s in STYLE.findall(text)) + "\n</head>", 1)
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
                               "--virtual-time-budget=6000", "--dump-dom", deck.as_uri() + "?print"],
                              text=True, capture_output=True, check=False, timeout=90)
    match = re.search(r'<pre id="words-report">(.*?)</pre>', proc.stdout, re.S)
    if not match:
        raise AssertionError(f"{theme}: no report ({BROWSER} exit {proc.returncode})\n{proc.stderr[-2000:]}")
    return json.loads(html.unescape(match.group(1)))


@unittest.skipUnless(BROWSER, "needs a headless Chromium")
class WholeWords(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        themes = deck_themes()
        with ThreadPoolExecutor(4) as pool:
            cls.reports = dict(zip(themes, pool.map(render, themes)))

    def assert_empty(self, key):
        self.assertEqual(len(self.reports), 12)
        found = [f"{theme} #{sid}: {item[key]}" for theme, report in self.reports.items() for sid, item in report.items() if item[key]]
        self.assertFalse(found, "\n" + "\n".join(found))

    def test_every_slide_is_fitted(self):
        self.assertTrue(all(item["fit"] for report in self.reports.values() for item in report.values()))

    def test_no_word_spans_two_lines(self):
        self.assert_empty("split")

    def test_content_ends_inside_the_slide_padding(self):
        self.assert_empty("outside")

    def test_text_does_not_overlap_text(self):
        self.assert_empty("overlap")

    def test_each_drawing_stands_over_its_card(self):
        self.assert_empty("astray")

    def test_demos_are_not_shrunk_to_a_tiny_block(self):
        self.assert_empty("tiny")

    def test_text_is_at_least_26_px_before_the_fit_zoom(self):
        self.assert_empty("small")


if __name__ == "__main__":
    unittest.main()

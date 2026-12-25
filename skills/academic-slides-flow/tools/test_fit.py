#!/usr/bin/env python3
"""Fill layout contract (assets/fit): a fixture deck built from shells/deck.html is rendered headless,
on screen and in ?print, and the settled layout is measured in the browser."""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from build_catalog import component_parts

SKILL = Path(__file__).resolve().parent.parent
BROWSER = next((b for b in ("brave", "chromium", "google-chrome-stable", "google-chrome") if shutil.which(b)), None)
STYLE = re.compile(r"<style>.*?</style>", re.S)
DRAWN = {"formula": "formula-hero", "espera-fcfs": "illustrated-timeline", "cola-de-listos": "ready-queue",
         "inicio-de-c": "schedule-compare", "ruta-cache": "cache-route"}  # slide id -> component

SLIDES = """
<section class="slide alt has-mascot" id="cover">
  <p class="kicker">Materia</p>
  <h1 class="title xl">Portada</h1>
  <svg class="mascot in" viewBox="0 0 200 200" role="img" aria-label="Pingo saluda"><use href="#m-pingo-cheer"/></svg>
  <p class="mascot-say">¡Hola!</p>
</section>
<section class="slide" id="sparse">
  <p class="kicker">Cierre</p>
  <h1 class="title sm">Dos ideas</h1>
  <ol class="recap"><li><span class="dot">1</span>Uno</li><li><span class="dot">2</span>Dos</li></ol>
</section>
<section class="slide split" id="flow">
  <p class="kicker">Proceso</p>
  <h1 class="title sm">Tres pasos</h1>
  <ol class="flow-steps"><li><span class="dot">1</span>A</li><li><span class="dot">2</span>B</li><li><span class="dot">3</span>C</li></ol>
</section>
<section class="slide deck-annotated-code" id="code">
  <p class="kicker">Código</p>
  <h1 class="title sm">Una línea larga</h1>
  <div class="code-example">
<pre class="code-block"><code><span class="hl">x = 1</span><span>resultado = calcular(x, y, z, w) + otra_funcion(x)</span><span>print(x)</span></code></pre>
    <div class="code-notes"><p class="code-note" data-line="1">Entrada</p></div>
  </div>
</section>
<section class="slide" id="calc">
  <p class="kicker">Cálculo</p>
  <h1 class="title sm">Una fila</h1>
  <ul class="calc-rows"><li class="key"><span class="f">rho = lambda / mu</span><span class="s">3 / 4 con una sustitución bastante más larga que la columna</span><span class="res">75 %</span></li></ul>
</section>
<section class="slide has-mascot" id="mascot">
  <p class="kicker">Ojo</p>
  <h1 class="title sm">Un personaje dentro</h1>
  <ol class="recap"><li><span class="dot">1</span>Uno</li></ol>
  <svg class="mascot in" viewBox="0 0 200 200" role="img" aria-label="Pingo señala"><use href="#m-pingo-point"/></svg>
  <p class="mascot-say">¡Mira esto!</p>
</section>
<section class="slide split has-mascot" id="splitmascot">
  <p class="kicker">Ojo</p>
  <h1 class="title sm">Al costado</h1>
  <ol class="recap"><li><span class="dot">1</span>Uno</li></ol>
  <svg class="mascot in" viewBox="0 0 200 200" role="img" aria-label="Capi pregunta"><use href="#m-capi-ask"/></svg>
  <p class="mascot-say">¿Y ahora?</p>
</section>
<section class="slide" id="row">
  <p class="kicker">Bases de datos</p>
  <h1 class="title sm">La clave primaria identifica cada fila</h1>
  <div class="mascot-row">
    <svg class="mascot beside l" viewBox="0 0 200 200" role="img" aria-label="Pingo señala"><use href="#m-pingo-point"/></svg>
    <p class="mascot-say">¡Esto entra en el examen!</p>
    <div class="mascot-target"><p>Campo que nunca se repite.</p></div>
  </div>
</section>
<section class="slide" id="own">
  <div class="mine"><p>Sin cabecera: la diapositiva conserva su propio layout.</p></div>
</section>
"""

REPORT = """
<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  document.body.classList.add("fitting"); // measure the settled layout, not a header halfway through its entrance
  const out = {};
  document.querySelectorAll(".slide").forEach((slide) => {
    const r = slide.getBoundingClientRect(), s = r.height / 1080, cs = getComputedStyle(slide);
    const box = { left: r.left + parseFloat(cs.paddingLeft) * s, right: r.right - parseFloat(cs.paddingRight) * s,
                  top: r.top + parseFloat(cs.paddingTop) * s, bottom: r.bottom - parseFloat(cs.paddingBottom) * s };
    const inside = (b, o) => b.left >= o.left - 1 && b.right <= o.right + 1 && b.top >= o.top - 1 && b.bottom <= o.bottom + 1;
    const wrap = slide.querySelector(":scope > .fit"), mascot = slide.querySelector(":scope > .mascot");
    const say = slide.querySelector(":scope > .mascot-say");
    const item = { fit: !!wrap };
    if (wrap) {
      item.drawnInPadding = [...wrap.querySelectorAll("svg, .katex-html .base, .parts li")].every((el) => inside(el.getBoundingClientRect(), box));
      item.zoom = parseFloat(wrap.style.zoom);
      item.inPadding = [...slide.children].filter((el) => !el.matches(".notes, .foot, .mascot, .mascot-say"))
        .every((el) => inside(el.getBoundingClientRect(), box));
      item.codeInside = [...wrap.querySelectorAll(".code-block")].every((pre) => {
        const ps = getComputedStyle(pre), inner = pre.clientWidth - parseFloat(ps.paddingLeft) - parseFloat(ps.paddingRight);
        return [...pre.querySelectorAll("code > span")].every((line) => line.scrollWidth <= line.clientWidth + 1)
          && [...pre.querySelectorAll("span:not(.hl)")].every((line) => line.offsetWidth <= inner + 1);
      });
      // Absolutely positioned parts (a speech bubble above a mascot-row) must not climb onto the header.
      const head = [...slide.querySelectorAll(":scope > :is(.kicker, .title, .lead)")].map((el) => el.getBoundingClientRect());
      item.headerClear = [wrap, ...wrap.querySelectorAll("*")].every((el) => {
        const b = el.getBoundingClientRect();
        return !b.width || head.every((h) => b.bottom <= h.top + 1 || b.top >= h.bottom - 1 || b.right <= h.left + 1 || b.left >= h.right - 1);
      });
      item.rowsInside = [...wrap.querySelectorAll(".calc-rows li")].every((li) => {
        const b = li.getBoundingClientRect();
        return [...li.children].every((c) => { const k = c.getBoundingClientRect(); return k.left >= b.left - 1 && k.right <= b.right + 1; });
      });
    }
    if (mascot) item.mascotInside = inside(mascot.getBoundingClientRect(), r);
    if (say) item.sayInside = inside(say.getBoundingClientRect(), r);
    if (mascot && wrap) item.clearOfMascot = wrap.getBoundingClientRect().right <= mascot.getBoundingClientRect().left + 1;
    out[slide.id] = item;
  });
  const pre = document.createElement("pre");
  pre.id = "fit-report";
  pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
}, 50)));
</script>
"""


def styles(*names: str) -> str:
    return "\n".join("\n".join(STYLE.findall((SKILL / "components" / f"{n}.html").read_text(encoding="utf-8"))) for n in names)


def component_deck(names) -> tuple[str, str, str]:
    """Head, slides and scripts of the components whose real markup once pinned the zoom at its floor."""
    parts = [component_parts(name, "../") for name in names]
    head = "\n".join("\n".join([style, *links]) for style, links, _, _ in parts)
    return head, "\n".join(p[3] for p in parts), "\n".join(s for p in parts for s in p[2])


def render(query: str, theme: str | None = None, names=tuple(DRAWN.values())) -> dict:
    """The fixture slides in the shell's theme or, given a theme, the real slides of the named components."""
    head, slides, scripts = component_deck(names) if theme else (
        styles("recap", "flow-steps", "deck-annotated-code", "calc-rows", "mascot"), SLIDES, "")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ("themes", "assets"):
            (root / name).symlink_to(SKILL / name, target_is_directory=True)
        (root / "deck").mkdir()
        shell = (SKILL / "shells" / "deck.html").read_text(encoding="utf-8")
        html = shell.replace("</head>", head + "\n</head>", 1)
        if theme:
            html = re.sub(r"themes/(?!deck-base)[\w-]+\.css", f"themes/{theme}.css", html)
        html = re.sub(r'<div id="stage">.*?<div id="notes"></div>',
                      lambda _: '<div id="stage">' + slides.replace('class="slide', 'class="slide active', 1) + '<div id="notes"></div>',
                      html, count=1, flags=re.S)
        html = html.replace("</body>", scripts + REPORT + "</body>", 1)
        page = root / "deck" / "index.html"
        page.write_text(html, encoding="utf-8")
        proc = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--window-size=1920,1080", "--virtual-time-budget=6000",
                               "--dump-dom", page.as_uri() + query], text=True, capture_output=True, check=False, timeout=60)
    match = re.search(r'<pre id="fit-report">(.*?)</pre>', proc.stdout, re.S)
    if not match:
        raise AssertionError(f"no fit report ({BROWSER} exit {proc.returncode})\n{proc.stderr[-2000:]}")
    return json.loads(match.group(1))


@unittest.skipUnless(BROWSER, "needs a headless Chromium")
class FillLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modes = {"screen": render(""), "print": render("?print")}

    def test_shell_links_the_fit_runtime(self):
        shell = (SKILL / "shells" / "deck.html").read_text(encoding="utf-8")
        self.assertIn('<script src="../assets/fit/fit.js"></script>', shell)

    def test_sparse_content_is_zoomed_up_and_stays_inside_the_padding(self):
        for mode, report in self.modes.items():
            for sid in ("sparse", "flow", "mascot"):
                self.assertTrue(report[sid]["fit"], f"{mode} {sid}")
                self.assertGreater(report[sid].get("zoom", 0), 1.05, f"{mode} {sid}")  # flow-steps arrows (::after) must not block it
                self.assertTrue(report[sid].get("inPadding"), f"{mode} {sid}")

    def test_code_lines_stay_inside_the_code_block_padding(self):
        for mode, report in self.modes.items():
            self.assertTrue(report["code"]["fit"], mode)
            self.assertTrue(report["code"]["inPadding"], mode)
            self.assertTrue(report["code"]["codeInside"], mode)

    def test_calc_rows_grow_with_their_content(self):
        for mode, report in self.modes.items():
            self.assertTrue(report["calc"].get("inPadding"), mode)
            self.assertTrue(report["calc"].get("rowsInside"), mode)

    def test_zoomed_content_never_climbs_onto_the_header(self):
        for mode, report in self.modes.items():
            for sid, item in report.items():
                if item["fit"]:
                    self.assertTrue(item.get("headerClear"), f"{mode} {sid}")

    def test_alt_slides_and_slides_without_a_header_keep_their_layout(self):
        for mode, report in self.modes.items():
            self.assertFalse(report["cover"]["fit"], mode)
            self.assertFalse(report["own"]["fit"], mode)

    def test_a_character_inside_stands_whole_in_the_slide_beside_the_content(self):
        for mode, report in self.modes.items():
            for sid in ("mascot", "splitmascot", "cover"):
                self.assertTrue(report[sid]["mascotInside"], f"{mode} {sid}")
                self.assertTrue(report[sid]["sayInside"], f"{mode} {sid}")
            for sid in ("mascot", "splitmascot"):
                self.assertTrue(report[sid].get("clearOfMascot"), f"{mode} {sid}")

    def test_formula_and_drawings_shrink_or_grow_to_fit_the_padding(self):
        for theme in ("deportivo", "retro", "terminal"):
            for mode, query in (("screen", ""), ("print", "?print")):
                report = render(query, theme)
                for sid in DRAWN:
                    with self.subTest(theme=theme, mode=mode, slide=sid, zoom=report[sid].get("zoom")):
                        self.assertGreater(report[sid].get("zoom", 0), 0.65)  # 0.6 is the search floor
                        self.assertTrue(report[sid]["inPadding"])
                        self.assertTrue(report[sid]["drawnInPadding"])

    def test_a_tilted_title_does_not_shrink_the_content(self):
        report = render("?print", "pop", ("recap", "sheet-frame"))
        for sid in ("cierre", "lamina"):
            with self.subTest(slide=sid):
                self.assertGreater(report[sid]["zoom"], 0.65)

    def test_crop_marks_outside_the_cards_do_not_shrink_the_slide(self):
        for theme in ("plano-durazno", "plano-lavanda", "plano-menta"):
            with self.subTest(theme=theme):
                report = render("?print", theme, ("deck-compare",))["comparacion"]
                self.assertGreater(report["zoom"], 0.75)
                self.assertTrue(report["inPadding"])


if __name__ == "__main__":
    unittest.main()

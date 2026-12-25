#!/usr/bin/env python3
"""Openers contract (cover, question-hook, section-divider): the component slides, the same slides with a
7-word title and a plain cover are built from shells/deck.html and measured headless in every deck theme. The long cover drops .xl, as the component header asks."""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
BROWSER = next((b for b in ("brave", "chromium", "google-chrome-stable", "google-chrome") if shutil.which(b)), None)
STYLE = re.compile(r"<style>.*?</style>", re.S)
SLIDE = re.compile(r'<section class="slide.*?</section>', re.S)
THEMES = ["deportivo", "metro-deck", "pizarra", "editorial", "terminal", "bauhaus", "cuaderno", "pop", "retro",
          "plano-lavanda", "plano-durazno", "plano-menta"]
LONG = {
    "cover": "Planificación de CPU en sistemas operativos modernos",
    "question-hook": "¿Qué proceso debería usar la CPU ahora?",
    "section-divider": "Algoritmos de planificación con y sin expropiación",
}
PLAIN = """
<section class="slide alt cover" id="plain">
  <p class="kicker">Sistemas Operativos · Unidad 2</p>
  <h1 class="title xl">Planificación de <span class="a">procesos</span></h1>
  <p class="lead">Grupo 3 · 6 min</p>
</section>
"""

REPORT = """
<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  const ctx = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const rgb = (color) => { ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = color; ctx.fillRect(0, 0, 1, 1); return [...ctx.getImageData(0, 0, 1, 1).data]; };
  const lum = (c) => { const [r, g, b] = c.map((v) => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; };
  const contrast = (el) => {
    let host = el;
    while (rgb(getComputedStyle(host).backgroundColor)[3] < 255) host = host.parentElement;
    const back = rgb(getComputedStyle(host).backgroundColor), text = rgb(getComputedStyle(el).color), alpha = parseFloat(getComputedStyle(el).opacity);
    const a = lum(text.slice(0, 3).map((v, i) => v * alpha + back[i] * (1 - alpha))), b = lum(back.slice(0, 3));
    return (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
  };
  const out = {};
  document.querySelectorAll(".slide").forEach((slide) => {
    const r = slide.getBoundingClientRect(), box = (el) => el.getBoundingClientRect();
    const hit = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
    const parts = [...slide.children].filter((el) => !el.matches(".notes"));
    const texts = parts.filter((el) => !el.matches(".mascot"));
    const character = slide.querySelector(":scope > .mascot:not(.pingo-signature)");
    const steps = [...slide.querySelectorAll(".sec-path > *")];
    const small = [...slide.querySelectorAll(":scope > *:not(.notes, svg), :scope > *:not(.notes, svg) *")]
      .filter((el) => el.textContent.trim() && parseFloat(getComputedStyle(el).fontSize) < 26).map((el) => el.className);
    out[slide.id] = {
      pingos: slide.querySelectorAll('use[href^="#m-pingo-"]').length, signatures: slide.querySelectorAll(".pingo-signature").length,
      outside: parts.filter((el) => { const b = box(el); return b.left < r.left || b.right > r.right || b.top < r.top || b.bottom > r.bottom; }).map((el) => el.className.baseVal ?? el.className),
      spill: [...slide.querySelectorAll(".title, .sec-path > *")].filter((el) => el.scrollWidth > el.clientWidth + 1).map((el) => el.textContent),
      overlaps: texts.flatMap((a, i) => texts.slice(i + 1).filter((b) => hit(box(a), box(b))).map((b) => a.className + " / " + b.className)),
      titleOnCharacter: character && hit(box(slide.querySelector(".title")), box(character)),
      feetInPlinth: character && box(character).bottom - box(slide.querySelector(".cover > .lead, .ask-cue")).top,
      small, current: steps.map((el, i) => el.getAttribute("aria-current") === "step" ? i + 1 : 0).filter(Boolean),
      number: parseInt(slide.querySelector(".sec-num")?.textContent, 10), currentIsDistinct: new Set(steps.map((el) => getComputedStyle(el).backgroundColor)).size === 2,
      panel: [...slide.querySelectorAll(".cover.has-mascot > .lead, .ask-cue, .sec-path > *")].map(contrast),
    };
  });
  const pre = document.createElement("pre");
  pre.id = "openers-report";
  pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
}, 50)));
</script>
"""


def fixture() -> tuple[str, str]:
    styles, slides = [], [PLAIN]
    for name in (*LONG, "mascot"):
        text = (SKILL / "components" / f"{name}.html").read_text(encoding="utf-8")
        styles += STYLE.findall(text)
        if name in LONG:
            slide = SLIDE.search(text).group(0)
            for sid, html in ((name, slide), (f"{name}-long", re.sub(r"(<h1[^>]*>).*?(</h1>)", rf"\g<1>{LONG[name]}\g<2>", slide, flags=re.S))):
                html = html.replace('class="title xl"', 'class="title"') if sid == "cover-long" else html
                slides.append(re.sub(r'\bid="[^"]*"', f'id="{sid}"', html, count=1))
    return "\n".join(styles), "\n".join(slides)


def render(theme: str) -> dict:
    styles, slides = fixture()
    sprite = re.search(r'<svg [^>]*aria-hidden="true">.*?</svg>', (SKILL / "components" / "mascot-sprite.html").read_text(encoding="utf-8"), re.S).group(0)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        root = Path(tmp)
        for name in ("themes", "assets"):
            (root / name).symlink_to(SKILL / name, target_is_directory=True)
        (root / "deck").mkdir()
        html = (SKILL / "shells" / "deck.html").read_text(encoding="utf-8").replace("themes/deportivo.css", f"themes/{theme}.css")
        html = html.replace("<html ", '<html data-signature="pingo" ', 1).replace("</head>", styles + "\n</head>", 1).replace("<body>", "<body>\n" + sprite, 1)
        html = re.sub(r'<div id="stage">.*?<div id="notes"></div>', lambda _: f'<div id="stage">{slides}<div id="notes"></div>', html, count=1, flags=re.S)
        page = root / "deck" / "index.html"
        page.write_text(html.replace("</body>", REPORT + "</body>", 1), encoding="utf-8")
        proc = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", f"--user-data-dir={root / 'profile'}", "--window-size=1920,1080",
                               "--virtual-time-budget=6000", "--dump-dom", page.as_uri() + "?print"], text=True, capture_output=True, check=False, timeout=60)
    match = re.search(r'<pre id="openers-report">(.*?)</pre>', proc.stdout, re.S)
    if not match:
        raise AssertionError(f"no openers report ({BROWSER} exit {proc.returncode})\n{proc.stderr[-2000:]}")
    return json.loads(match.group(1).replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&"))


@unittest.skipUnless(BROWSER, "needs a headless Chromium")
class Openers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.themes = {theme: render(theme) for theme in THEMES}

    def each(self, *names):
        return [(f"{theme} {sid}", item) for theme, report in self.themes.items() for sid, item in report.items()
                if sid.removesuffix("-long") in names]

    def test_one_full_size_pingo_opens_the_talk_and_asks_the_question(self):
        for where, item in self.each("cover", "question-hook"):
            self.assertEqual((item["pingos"], item["signatures"]), (1, 0), where)

    def test_the_title_never_touches_the_character(self):
        for where, item in self.each("cover", "question-hook"):
            self.assertIs(item["titleOnCharacter"], False, where)

    def test_pingo_stands_on_the_plinth(self):  # a title that overflows its column pushes the plinth away from his feet
        for where, item in self.each("cover", "question-hook"):
            self.assertAlmostEqual(item["feetInPlinth"], 540 * .035, delta=2, msg=where)

    def test_everything_stays_inside_the_slide_without_overlaps_or_small_text(self):
        bad = {where: found for where, item in self.each("cover", "question-hook", "section-divider", "plain")
               if any(found := (item["outside"], item["spill"], item["overlaps"], item["small"]))}
        self.assertEqual(bad, {})

    def test_the_section_divider_marks_the_current_section(self):
        for where, item in self.each("section-divider"):
            self.assertEqual(item["current"], [item["number"]], where)
            self.assertTrue(item["currentIsDistinct"], where)

    def test_team_line_cue_and_section_names_are_readable(self):
        for where, item in self.each("cover", "question-hook", "section-divider"):
            self.assertTrue(item["panel"], where)
            self.assertGreaterEqual(min(item["panel"]), 4.5, where)


if __name__ == "__main__":
    unittest.main()

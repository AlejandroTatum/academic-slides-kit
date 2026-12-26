#!/usr/bin/env python3
"""Tests for check_deck.py. Public CLI only."""

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).with_name("check_deck.py")


def run(html: str, *args: str, files: dict[str, str] | None = None, fake_dom: bool = False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        path = root / "deck.html"
        path.write_text(html, encoding="utf-8")
        for name, text in (files or {}).items():
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")
        env = None
        if fake_dom:
            brave = root / "brave"
            brave.write_text('#!/bin/sh\nprintf \'<pre id="check-report">[]</pre>\\n\'\n', encoding="utf-8")
            brave.chmod(0o755)
            env = {**os.environ, "PATH": str(root) + os.pathsep + os.environ.get("PATH", "")}
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        proc = subprocess.run(
            [sys.executable, str(TOOL), str(path), *args],
            text=True,
            capture_output=True,
            check=False,
            env=env,
        )
        after = hashlib.sha256(path.read_bytes()).hexdigest()
        return proc, before == after


def run_many(decks: dict[str, str | None], *args: str, browser: str | None = None):
    """One call over several decks, by relative path; None stands for a file that does not exist."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, html in decks.items():
            if html is not None:
                (root / name).write_text(html, encoding="utf-8")
        env = None
        if browser:
            (root / "bin").mkdir()
            brave = root / "bin" / "brave"
            brave.write_text(browser, encoding="utf-8")
            brave.chmod(0o755)
            env = {**os.environ, "PATH": str(root / "bin") + os.pathsep + os.environ.get("PATH", "")}
        proc = subprocess.run(
            [sys.executable, str(TOOL), *decks, *args], text=True, capture_output=True, check=False, cwd=root, env=env
        )
        live = root / "live.log"
        return proc, [int(n) for n in live.read_text().split()] if live.exists() else []


GUIDE_OK = """<!DOCTYPE html>
<html data-mode="guide"><head><style>
html, body { font-size: 10.5pt; }
</style></head><body>
<section class="page" id="p1"><p>Texto.</p><a href="#p1">volver</a></section>
</body></html>
"""

DECK_OK = """<!DOCTYPE html>
<html data-mode="deck"><head><style>
p { font-size: 32px; }
.kicker { font-size: 26px; }
.title { font: 400 104px/1.02 Georgia, serif; }
</style></head><body>
<section class="slide" id="s1"><p class="kicker">SEMANA</p><h1 class="title">Título</h1><p>Una idea.</p></section>
</body></html>
"""


def deck(*slides: str) -> str:
    body = "\n".join(slides)
    return DECK_OK.replace(
        '<section class="slide" id="s1"><p class="kicker">SEMANA</p><h1 class="title">Título</h1><p>Una idea.</p></section>',
        body,
    )


FOUR_ITEMS = '<section class="slide" id="s1"><h1 class="title">Lista</h1><ul><li>uno</li><li>dos</li><li>tres</li><li>cuatro</li></ul></section>'
WORDY = (
    '<section class="slide" id="s1"><h1 class="title">Título</h1><p>'
    + " ".join(f"palabra{i}" for i in range(34))
    + "</p></section>"
)


class DensityTests(unittest.TestCase):
    def test_too_many_items_fails_and_names_slide(self):
        proc, same = run(deck(FOUR_ITEMS), "--mode", "deck", "--expect", "1")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stderr, "")
        self.assertTrue(same)
        self.assertEqual(proc.stdout, "count: pass\nanchors: pass\nfonts: local\nfont-size: pass\ndensity: slide 1 (#s1): 4 items, 5 words\ndensity: slide 1 (#s1) has 4 items (max 3)\noverflow: skipped\n")
        self.assertNotIn("density: pass", proc.stdout)

    def test_too_many_words_fails(self):
        proc, same = run(deck(WORDY), "--mode", "deck", "--expect", "1")
        self.assertEqual(proc.returncode, 1)
        self.assertTrue(same)
        self.assertIn("density: slide 1 (#s1) has 35 words (max 30)\n", proc.stdout)

    def test_three_items_thirty_words_pass(self):
        slide = (
            '<section class="slide"><h1 class="title">Tres cosas</h1>'
            "<ul><li>uno</li><li>dos</li><li>tres</li></ul>"
            "<p>" + " ".join(["w"] * 25) + "</p></section>"
        )
        proc, _ = run(deck(slide), "--mode", "deck", "--expect", "1")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("density: pass\n", proc.stdout)

    def test_guiding_text_of_the_ideal_slide_passes_by_default(self):
        slide = (
            '<section class="slide" id="s1"><p class="kicker">01 · Problema</p>'
            '<h1 class="title">Dónde se pierde la memoria</h1><ul class="icon-row">'
            '<li>Sesión nueva<p class="desc">Arranca sin contexto previo</p></li>'
            '<li>Compactación<p class="desc">El resumen pierde detalles</p></li>'
            '<li>Otro agente<p class="desc">No sabe lo que aprendió el otro</p></li></ul></section>'
        )
        proc, _ = run(deck(slide), "--mode", "deck", "--expect", "1")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("density: pass\n", proc.stdout)

    def test_unnamed_slide_uses_position_only(self):
        slide = FOUR_ITEMS.replace(' id="s1"', "")
        ok = '<section class="slide"><h1 class="title">Ok</h1></section>'
        proc, _ = run(deck(ok, slide), "--mode", "deck", "--expect", "2")
        self.assertIn("density: slide 2 has 4 items (max 3)\n", proc.stdout)

    def test_item_class_counts_as_item(self):
        slide = '<section class="slide"><div class="item">a</div><div class="item">b</div><div class="item">c</div><div class="item">d</div></section>'
        proc, _ = run(deck(slide), "--mode", "deck", "--expect", "1")
        self.assertIn("density: slide 1 has 4 items (max 3)", proc.stdout)

    def test_notes_kicker_foot_and_code_do_not_count(self):
        many = " ".join(["x"] * 40)
        slide = (
            '<section class="slide"><p class="kicker">' + many + "</p>"
            '<h1 class="title">Idea</h1><pre>' + many + "</pre><code>" + many + "</code>"
            '<aside class="notes">' + many + "<ul><li>a</li><li>b</li><li>c</li><li>d</li></ul></aside>"
            '<div class="foot"><span>' + many + "</span></div></section>"
        )
        proc, _ = run(deck(slide), "--mode", "deck", "--expect", "1")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("density: pass\n", proc.stdout)

    def test_dense_slide_is_allowed(self):
        slide = FOUR_ITEMS.replace('class="slide"', 'class="slide" data-dense')
        proc, same = run(deck(slide, WORDY.replace('id="s1"', 'id="s2" data-dense')), "--mode", "deck", "--expect", "2")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue(same)
        self.assertEqual(proc.stderr, "")
        self.assertEqual(proc.stdout, "count: pass\nanchors: pass\nfonts: local\nfont-size: pass\ndensity: slide 1 (#s1): 4 items, 5 words (data-dense exempt)\ndensity: slide 2 (#s2): 0 items, 35 words (data-dense exempt)\ndensity: pass (2 dense slides allowed)\nwarn: density: 2 of 2 slides are data-dense (over 25%)\noverflow: skipped\n")

    def test_max_items_and_words_raise_the_default(self):
        proc, _ = run(deck(FOUR_ITEMS), "--mode", "deck", "--expect", "1", "--max-items", "4")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("density: pass\n", proc.stdout)
        proc, _ = run(deck(WORDY), "--mode", "deck", "--expect", "1", "--max-words", "35")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        proc, _ = run(deck(FOUR_ITEMS), "--mode", "deck", "--expect", "1", "--max-items", "2")
        self.assertIn("density: slide 1 (#s1) has 4 items (max 2)", proc.stdout)

    def test_raised_limit_still_fails_above_it(self):
        proc, _ = run(deck(WORDY), "--mode", "deck", "--expect", "1", "--max-words", "34")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("density: slide 1 (#s1) has 35 words (max 34)", proc.stdout)

    def test_limits_are_deck_only_and_positive(self):
        for args in (
            ("--mode", "guide", "--expect", "1", "--max-items", "5"),
            ("--mode", "deck", "--expect", "1", "--max-items", "0"),
            ("--mode", "deck", "--expect", "1", "--max-words", "-3"),
            ("--mode", "deck", "--expect", "1", "--max-words", "x"),
        ):
            proc, same = run(GUIDE_OK if "guide" in args else DECK_OK, *args)
            self.assertEqual(proc.returncode, 2, args)
            self.assertEqual(proc.stdout, "", args)
            self.assertIn("usage:", proc.stderr)
            self.assertTrue(same)

    def test_guide_output_has_no_density_line(self):
        proc, _ = run(GUIDE_OK.replace("Texto.", " ".join(["t"] * 80)), "--mode", "guide", "--expect", "1")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn("density", proc.stdout)


def slide(title: str, body: str = "", cls: str = "slide", attrs: str = "") -> str:
    return f'<section class="{cls}"{attrs}><h1 class="title">{title}</h1>{body}</section>'


def words(count: int) -> str:
    return "<p>" + " ".join(["w"] * count) + "</p>"


def warnings(*slides: str) -> tuple[int, list[str]]:
    proc, _ = run(deck(*slides), "--mode", "deck", "--expect", str(len(slides)))
    return proc.returncode, [line for line in proc.stdout.splitlines() if line.startswith("warn: ")]


class QualityGateTests(unittest.TestCase):
    def test_dense_slide_fails_above_sixty_words(self):
        for count, code in ((59, 0), (60, 1)):
            proc, _ = run(deck(slide("Idea", words(count), attrs=" data-dense")), "--mode", "deck", "--expect", "1")
            self.assertEqual(proc.returncode, code, proc.stdout)
        self.assertIn("density: slide 1 has 61 words (max 60 for data-dense)\n", proc.stdout)

    def test_max_words_raises_the_dense_ceiling_but_never_lowers_it(self):
        dense = deck(slide("Idea", words(60), attrs=" data-dense"))
        for limit, code in (("61", 0), ("40", 1)):
            proc, _ = run(dense, "--mode", "deck", "--expect", "1", "--max-words", limit)
            self.assertEqual(proc.returncode, code, proc.stdout)

    def test_warns_when_over_a_quarter_of_the_slides_are_dense(self):
        dense, plain = slide("Idea", attrs=" data-dense"), slide("Idea")
        self.assertEqual(warnings(dense, plain, plain, plain), (0, []))
        self.assertEqual(warnings(dense, plain, plain), (0, ["warn: density: 1 of 3 slides are data-dense (over 25%)"]))

    def test_warns_on_empty_titles(self):
        for title in ("Introducción", "Preguntas", "¿Preguntas?", "CONCLUSIONES", "Para llevarse", "Lo que aprendimos", "C2: contenedores", "Tema 3: capa de red"):
            with self.subTest(title=title):
                self.assertEqual(warnings(slide(title)), (0, [f"warn: title: slide 1 «{title}» states no point"]))

    def test_claims_questions_and_openers_are_not_empty_titles(self):
        for title in (
            "El margen es mínimo: con +5 % de carga crece la cola",
            "Tres ideas: turno, espera y prioridad",
            "La espera baja en cada ronda: 9, 6, 4",
            "C2: los contenedores comparten el kernel",
            "Resultado: empate",
            "¿Qué decide el planificador?",
            "Preguntas que el promedio no responde",
        ):
            with self.subTest(title=title):
                self.assertEqual(warnings(slide(title)), (0, []))
        for opener in ("cover", "section-divider", "question-hook"):
            with self.subTest(opener=opener):
                self.assertEqual(warnings(slide("Introducción", cls=f"slide alt {opener}")), (0, []))

    def test_warns_on_a_repeated_main_component(self):
        flow, other = slide("Idea", '<ol class="flow-steps"></ol>'), slide("Idea")
        self.assertEqual(warnings(flow, other, flow), (0, []))
        self.assertEqual(warnings(flow, flow), (0, ["warn: component: flow-steps is the main component of slides 1, 2"]))
        self.assertEqual(warnings(flow, other, flow, other, flow), (0, ["warn: component: flow-steps is the main component of slides 1, 3, 5"]))
        frame = slide("Idea", cls="slide figure-full")  # a bare frame: each figure draws something else
        self.assertEqual(warnings(frame, frame, frame), (0, []))

    def test_only_the_main_component_of_content_slides_counts(self):
        cover = slide("Tema", '<svg class="mascot"></svg><ol class="flow-steps"></ol>', cls="slide cover")
        first = slide("Idea", '<div class="cycle-grid"><ul class="icon-row"></ul></div><svg class="mascot"></svg>')
        second = slide("Idea", '<div class="nested-rings"><ul class="icon-row"></ul></div><svg class="mascot"></svg>')
        self.assertEqual(warnings(cover, slide("Idea", '<ol class="flow-steps"></ol>'), first, second), (0, []))

    def test_numeric_cells_are_not_words(self):
        table = "<table><tr><th>Turno</th><td>−0.5</td><td>10 %</td><td><em>1 000</em></td><td>3 procesos</td></tr></table>"
        matrix = '<div class="g"><span class="cell">−3</span><span class="cell"><em>4.25</em></span><span class="cell">x</span></div>'
        indices = "<p>casillas (0,2) (1, 1), Beta(2,2)</p>"
        proc, _ = run(deck(slide("Idea", table + matrix + indices)), "--mode", "deck", "--expect", "1")
        self.assertIn("density: slide 1: 0 items, 9 words\n", proc.stdout)

    def test_numbers_outside_cells_still_count(self):
        proc, _ = run(deck(slide("Idea", "<p>10 20 30</p>")), "--mode", "deck", "--expect", "1")
        self.assertIn("density: slide 1: 0 items, 4 words\n", proc.stdout)


GEOMETRY = """<!DOCTYPE html><html data-mode="deck"><head><meta charset="utf-8"><style>
* { margin: 0; } p { font-size: 32px; }
.slide { position: relative; width: 1920px; height: 1080px; overflow: hidden; }
.foot { position: absolute; left: 140px; right: 140px; bottom: 46px; height: 30px; }
.at { position: absolute; left: 200px; }
figure { position: absolute; left: 200px; top: 200px; width: 900px; height: 400px; border: 4px solid; }
.notes { display: none; }
</style></head><body><section class="slide" id="s1">BODY<div class="foot"><span>Materia</span></div></section></body></html>"""


class CollisionTests(unittest.TestCase):
    def dom(self, body: str, mode: str = "deck"):
        html = GEOMETRY.replace("BODY", body)
        if mode == "guide":
            html = html.replace('data-mode="deck"', 'data-mode="guide"').replace('class="slide"', 'class="page slide"')
        proc, _ = run(html, "--mode", mode, "--expect", "1", "--dom")
        return proc.returncode, [line for line in proc.stdout.splitlines() if line.startswith("collision")], proc.stdout

    def test_content_over_the_footer_fails(self):
        for body, name in (
            ('<p class="at" style="top: 1000px">Texto &amp; pie</p>', "«Texto & pie»"),
            ('<svg class="at" style="top: 900px" width="200" height="120"><rect width="200" height="120"/></svg>', "SVG"),
            ('<img class="at" style="top: 900px" width="200" height="120" alt="Mapa">', "IMG"),
            ('<svg class="at" style="top: 900px" width="200" height="140"><symbol id="i" viewBox="0 0 10 10"><path d="M0 0h10v10z"/></symbol>'
             '<use href="#i" width="140" height="140"/></svg>', "SVG"),
            ('<svg class="at" style="top: 900px" width="200" height="140"><line x1="0" y1="115" x2="200" y2="115" stroke="#000" stroke-width="6"/></svg>', "SVG"),
            ('<svg class="at" style="top: 900px" width="200" height="140"><line x1="50" y1="0" x2="50" y2="140" stroke="#000" stroke-width="6"/></svg>', "SVG"),
            ('<svg class="at" style="top: 900px" width="200" height="140"><g transform="rotate(90 70 70)"><path d="M0 70H140" stroke="#000" stroke-width="8"/></g></svg>', "SVG"),
            ('<svg class="at" style="top: 900px" width="200" height="140"><rect width="200" height="120" stroke="#000" style="stroke-width: calc(1% + 2px)"/></svg>', "SVG"),
            ('<svg class="at" style="top: 900px" width="200" height="140"><line x1="0" y1="0" x2="0" y2="140" stroke="#000" stroke-width="6"/></svg>', "SVG"),
            ('<svg class="at" style="top: 900px" width="200" height="140"><rect y="115" width="200" height="1"/></svg>', "SVG"),
            ('<p class="at" data-step style="top: 1000px; opacity: 0">Paso</p>', "«Paso»"),
        ):
            with self.subTest(name=name):
                code, found, out = self.dom(body)
                self.assertEqual((code, found), (1, [f"collision: slide 1 {name} overlaps the footer"]), out)

    def test_text_outside_its_figure_frame_fails(self):
        code, found, out = self.dom('<figure><div style="height: 380px"></div><figcaption><p>Fuente: curso</p></figcaption></figure>')
        self.assertEqual((code, found), (1, ["collision: slide 1 «Fuente: curso» leaves its figure frame"]), out)

    def test_decoration_hidden_text_and_clean_slides_pass(self):
        for body in (
            '<p class="at" style="top: 900px">Texto</p>',
            '<div style="position: absolute; inset: 0 auto 0 0; width: 700px"><p>Panel</p></div>',
            '<svg class="mascot at" style="top: 900px" width="200" height="120"></svg>',
            '<p class="at" aria-hidden="true" style="top: 1000px">S1</p>',
            '<p class="at" style="top: 1000px; opacity: 0">Aviso</p>',
            '<div class="at" style="top: 900px; height: 60px; overflow: hidden"><p style="padding-top: 100px">Cortado</p></div>',
            '<img class="at" style="left: 0; top: 0" width="1920" height="1080" alt="">',
            '<svg class="at" style="left: 0; top: 0" width="1920" height="1080"><rect x="400" y="300" width="900" height="400"/>'
            '<rect width="1920" height="1080" fill="none"/></svg>',
            '<svg class="at" style="top: 300px"><g stroke="#000"><foreignObject width="100" height="100"><img alt="Logo" src="data:,"></foreignObject></g></svg>',
            '<svg class="at" style="top: 500px" width="1500" height="520" viewBox="0 0 100 100" preserveAspectRatio="none">'
            '<polyline vector-effect="non-scaling-stroke" points="0,90 50,40 100,94" fill="none" stroke="#000" stroke-width="4"/></svg>',
            '<svg class="at" style="top: 900px" width="200" height="140"><line x1="50" y1="0" x2="50" y2="101" stroke="#000" stroke-width="10"/></svg>',
            "<figure><p>Dentro</p></figure>",
            '<figure><span class="pin abs" style="position: absolute; left: -40px; top: 40px">1</span></figure>',
            '<figure style="border: 0"><div style="height: 390px"></div><p>Sin marco</p></figure>',
        ):
            with self.subTest(body=body):
                code, found, out = self.dom(body)
                self.assertEqual((code, found), (0, []), out)

    def test_text_with_its_own_background_across_the_frame_line_fails(self):
        for style in ("top: -24px", "top: 380px", "left: 950px"):
            with self.subTest(style=style):
                code, found, out = self.dom(f'<figure><p style="position: absolute; background: #fff; {style}">Etapa</p></figure>')
                self.assertEqual((code, found), (1, ["collision: slide 1 «Etapa» leaves its figure frame"]), out)

    def test_measures_after_the_content_is_fitted_once_fonts_are_ready(self):
        # Like assets/fit/fit.js: the layout only settles after load and the fonts, which are still loading at load.
        code, found, out = self.dom(
            '<style>@font-face { font-family: Late; src: url(data:font/woff2;base64,AAAA); }</style>'
            '<p class="at" id="late" style="top: 1000px">Texto</p>'
            "<script>addEventListener('load', () => { document.fonts.load('20px Late').catch(() => {});"
            " document.fonts.ready.then(() => { document.getElementById('late').style.top = '300px'; }); });</script>"
        )
        self.assertEqual((code, found), (0, []), out)

    def test_guide_mode_has_no_collision_check(self):
        code, found, out = self.dom('<p class="at" style="top: 1000px">Texto</p>', mode="guide")
        self.assertEqual((code, found), (0, []), out)


class CheckDeckTests(unittest.TestCase):
    def test_guide_pass_leaves_file_unchanged(self):
        proc, same = run(GUIDE_OK, "--mode", "guide", "--expect", "1")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertTrue(same)
        self.assertEqual(
            proc.stdout,
            "count: pass\nanchors: pass\nfonts: local\nfont-size: pass\noverflow: skipped\n",
        )

    def test_deck_chrome_below_minimum_still_passes(self):
        proc, _ = run(DECK_OK, "--mode", "deck", "--expect", "1")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("font-size: pass", proc.stdout)

    def test_deck_pass_output_order(self):
        proc, same = run(DECK_OK, "--mode", "deck", "--expect", "1")
        self.assertTrue(same)
        self.assertEqual(
            proc.stdout,
            "count: pass\nanchors: pass\nfonts: local\nfont-size: pass\ndensity: slide 1 (#s1): 0 items, 3 words\ndensity: pass\noverflow: skipped\n",
        )

    def test_count_mismatch(self):
        proc, same = run(GUIDE_OK, "--mode", "guide", "--expect", "2")
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stderr, "")
        self.assertTrue(same)
        self.assertIn("count: expected 2, found 1", proc.stdout)
        self.assertNotIn("count: pass", proc.stdout)

    def test_deck_does_not_count_pages(self):
        html = GUIDE_OK.replace('data-mode="guide"', 'data-mode="deck"').replace(
            "10.5pt", "28px"
        )
        proc, _ = run(html, "--mode", "deck", "--expect", "1")
        self.assertIn("count: expected 1, found 0", proc.stdout)
        self.assertEqual(proc.returncode, 1)

    def test_missing_anchor(self):
        html = GUIDE_OK.replace('href="#p1"', 'href="#falta"')
        proc, _ = run(html, "--mode", "guide", "--expect", "1")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("anchors: missing id for #falta", proc.stdout)

    def test_external_href_is_not_an_anchor(self):
        html = GUIDE_OK.replace(
            '<a href="#p1">volver</a>',
            '<a href="https://example.com/x#no">ext</a>',
        )
        proc, _ = run(html, "--mode", "guide", "--expect", "1")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_remote_font(self):
        html = GUIDE_OK.replace(
            "<style>",
            '<link href="https://fonts.googleapis.com/css2?family=X" rel="stylesheet"><style>',
        )
        proc, _ = run(html, "--mode", "guide", "--expect", "1")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("fonts: remote fonts.googleapis.com", proc.stdout)

    def test_guide_body_below_minimum(self):
        proc, _ = run(GUIDE_OK.replace("10.5pt", "9pt"), "--mode", "guide", "--expect", "1")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("font-size:", proc.stdout)
        self.assertNotIn("font-size: pass", proc.stdout)

    def test_deck_body_below_minimum(self):
        proc, _ = run(DECK_OK.replace("32px", "12px"), "--mode", "deck", "--expect", "1")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("font-size:", proc.stdout)
        self.assertNotIn("font-size: pass", proc.stdout)

    def test_missing_body_size_fails(self):
        html = """<!DOCTYPE html><html><body>
<section class="slide" id="s1"><p>Una idea.</p></section>
</body></html>"""
        proc, _ = run(html, "--mode", "deck", "--expect", "1")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("font-size: missing body size", proc.stdout)

    def test_outline_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            html = root / "deck.html"
            outline = root / "outline.txt"
            html.write_text(GUIDE_OK, encoding="utf-8")
            outline.write_text("# approved\n\nUna idea\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(TOOL), str(html), "--mode", "guide", "--outline", str(outline)],
                text=True,
                capture_output=True,
                check=False,
            )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("count: pass", proc.stdout)

    def test_linked_font_must_exist(self):
        html = """<!DOCTYPE html><html><head>
<link rel="stylesheet" href="theme.css">
</head><body>
<section class="page" id="p1"><p>Texto.</p></section>
</body></html>"""
        css = """@font-face { font-family: "X"; src: url(fonts/missing.woff2) format("woff2"); }
html, body { font-size: 10.5pt; }"""
        proc, _ = run(html, "--mode", "guide", "--expect", "1", files={"theme.css": css})
        self.assertEqual(proc.returncode, 1)
        self.assertIn("fonts: missing fonts/missing.woff2", proc.stdout)

    def test_dom_scope_for_both_modes(self):
        scope = "overflow: scope: page-boundary overflow only; not inter-element overlaps, composition, or visual quality\n"
        for mode, html, density in (
            ("guide", GUIDE_OK, ""),
            ("deck", DECK_OK, "density: slide 1 (#s1): 0 items, 3 words\ndensity: pass\n"),
        ):
            with self.subTest(mode=mode):
                proc, same = run(html, "--mode", mode, "--expect", "1", "--dom", fake_dom=True)
                self.assertEqual(proc.returncode, 0)
                self.assertEqual(proc.stderr, "")
                self.assertTrue(same)
                self.assertEqual(proc.stdout, "count: pass\nanchors: pass\nfonts: local\nfont-size: pass\n" + density + scope + "overflow: pass\n")

    def test_help_describes_dom_scope(self):
        proc, same = run(GUIDE_OK, "--help")
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")
        self.assertTrue(same)
        self.assertEqual(proc.stderr, "usage: check_deck.py HTML [HTML ...] --mode deck|guide (--expect N | --outline FILE) [--dom] [--max-items N] [--max-words N]\n--dom: checks page-boundary overflow only; not inter-element overlaps, composition, or visual quality\n"
            "--dom in deck mode also fails: content over the .foot strip; text outside its own bordered figure\n"
            "deck density: a data-dense slide may pass 3 items and 30 words, but not 60 words (or --max-words, if higher); purely numeric table and matrix cells are not words\n"
            "deck warnings (exit code unchanged): over 25% data-dense slides, empty titles, a main component on 3+ slides or 2 in a row\n")

    def test_dom_overflow_uses_the_linked_stylesheet(self):
        html = """<!DOCTYPE html><html data-mode="deck"><head>
<link rel="stylesheet" href="themes/t.css">
</head><body>
<section class="slide" id="s1"><p class="wide">Ancho.</p></section>
</body></html>"""
        css = """p { font-size: 32px; }
.slide { position: relative; width: 1920px; height: 1080px; overflow: hidden; }
.wide { width: 2600px; }"""
        proc, same = run(html, "--mode", "deck", "--expect", "1", "--dom", files={"themes/t.css": css})
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertTrue(same)
        self.assertIn("overflow: slide 1 P.wide exceeds page\n", proc.stdout)

    def test_dom_measures_the_requested_mode_whatever_the_html_declares(self):
        wide = '<div style="width: 9000px">x</div>'
        deck_html = deck(f'<section class="slide"><p>Idea</p>{wide}</section>')
        guide_html = GUIDE_OK.replace("<p>Texto.</p>", f"<p>Texto.</p>{wide}")
        for mode, name, html in (("deck", "slide", deck_html), ("guide", "page", guide_html)):
            other = "guide" if mode == "deck" else "deck"
            for declared in ("", f' data-mode="{other}"', f' data-mode="{mode}"'):
                with self.subTest(mode=mode, declared=declared):
                    proc, same = run(html.replace(f' data-mode="{mode}"', declared), "--mode", mode, "--expect", "1", "--dom")
                    self.assertEqual(proc.returncode, 1, proc.stdout)
                    self.assertIn(f"overflow: {name} 1 DIV exceeds page\n", proc.stdout)
                    self.assertTrue(same)

    def test_dom_overflow_passes_when_the_linked_stylesheet_fits(self):
        html = """<!DOCTYPE html><html data-mode="deck"><head>
<link rel="stylesheet" href="themes/t.css">
</head><body>
<section class="slide" id="s1"><svg class="icon" width="2600" height="10"></svg></section>
</body></html>"""
        css = """p { font-size: 32px; }
.slide { position: relative; width: 1920px; height: 1080px; overflow: hidden; }
.icon { width: 200px; }"""
        proc, _ = run(html, "--mode", "deck", "--expect", "1", "--dom", files={"themes/t.css": css})
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("overflow: pass\n", proc.stdout)

    def test_dom_overflow_measures_the_settled_layout_not_an_entrance_animation(self):
        html = """<!DOCTYPE html><html data-mode="deck"><head>
<link rel="stylesheet" href="themes/t.css">
</head><body>
<section class="slide" id="s1"><p class="title">Hola</p></section>
</body></html>"""
        css = """p { font-size: 32px; }
.slide { position: relative; width: 1920px; height: 1080px; overflow: hidden; }
.title { animation: enter 5s both; }
@keyframes enter { from { translate: -3000px 0; } to { translate: none; } }"""
        proc, _ = run(html, "--mode", "deck", "--expect", "1", "--dom", files={"themes/t.css": css})
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("overflow: pass\n", proc.stdout)

    def test_usage_without_count(self):
        proc, _ = run(GUIDE_OK, "--mode", "guide")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("usage:", proc.stderr)
        self.assertEqual(proc.stdout, "")


class SeveralDecksTests(unittest.TestCase):
    ARGS = ("--mode", "deck", "--expect", "1")
    PASS = (
        "count: pass\nanchors: pass\nfonts: local\nfont-size: pass\n"
        "density: slide 1 (#s1): 0 items, 3 words\ndensity: pass\noverflow: skipped\n"
    )

    def test_several_passing_decks_exit_0(self):
        proc, _ = run_many({"b.html": DECK_OK, "a.html": DECK_OK}, *self.ARGS)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, f"== b.html\n{self.PASS}== a.html\n{self.PASS}")
        self.assertEqual(proc.stderr, "")

    def test_one_failing_deck_exits_1_and_keeps_the_order_given(self):
        proc, _ = run_many({"c.html": DECK_OK, "a.html": deck(FOUR_ITEMS), "b.html": DECK_OK}, *self.ARGS)
        self.assertEqual(proc.returncode, 1, proc.stderr)
        failed = self.PASS.replace("0 items, 3 words", "4 items, 5 words").replace(
            "density: pass", "density: slide 1 (#s1) has 4 items (max 3)"
        )
        self.assertEqual(proc.stdout, f"== c.html\n{self.PASS}== a.html\n{failed}== b.html\n{self.PASS}")

    def test_a_missing_file_does_not_hide_the_others(self):
        proc, _ = run_many({"a.html": DECK_OK, "gone.html": None, "b.html": DECK_OK}, *self.ARGS)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(
            proc.stdout, f"== a.html\n{self.PASS}== gone.html\nread: error FileNotFoundError\n== b.html\n{self.PASS}"
        )
        self.assertEqual(proc.stderr, "")

    def test_an_unusable_link_does_not_hide_the_others(self):
        bad = DECK_OK.replace("<style>", '<link rel="stylesheet" href="a%00.css"><style>')
        proc, _ = run_many({"bad.html": bad, "b.html": DECK_OK}, *self.ARGS)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, f"== bad.html\nread: error ValueError\n== b.html\n{self.PASS}")

    def test_a_file_name_that_is_not_utf_8_does_not_hide_the_others(self):
        proc, _ = run_many({os.fsdecode(b"\xff.html"): DECK_OK, "b.html": DECK_OK}, *self.ARGS)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, f"== \\udcff.html\n{self.PASS}== b.html\n{self.PASS}")

    def test_a_single_deck_prints_no_header(self):
        proc, _ = run_many({"a.html": DECK_OK}, *self.ARGS)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, self.PASS)
        proc, _ = run_many({"gone.html": None}, *self.ARGS)
        self.assertEqual((proc.returncode, proc.stdout), (1, ""))
        self.assertIn("FileNotFoundError", proc.stderr)

    def test_browsers_run_together_but_never_more_than_4(self):
        browser = """#!/bin/sh
mkdir -p live && : > "live/$$"
ls live | wc -l >> live.log
sleep 0.3
rm "live/$$"
printf '<pre id="check-report">[]</pre>\\n'
"""
        proc, live = run_many({f"{n}.html": DECK_OK for n in range(8)}, *self.ARGS, "--dom", browser=browser)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout.count("overflow: pass\n"), 8)
        self.assertEqual(len(live), 8)
        self.assertGreater(max(live), 1)
        self.assertLessEqual(max(live), 4)


if __name__ == "__main__":
    unittest.main()

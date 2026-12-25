#!/usr/bin/env python3
"""Tests for speaker_guide.py. Public CLI only."""

import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).parent
TOOL = TOOLS / "speaker_guide.py"
CHECK = TOOLS / "check_deck.py"
BROWSER = next((b for b in ("brave", "chromium", "google-chrome-stable", "google-chrome") if shutil.which(b)), None)

OUTLINE = """# Planificación de procesos
# duration: 10 min
# speakers: Ana, Luis
cover | Planificación de procesos | portada | Presentamos el tema.
icon-row | Qué decide el planificador | 3 íconos | Entra, dura, espera.
flow-steps | Ciclo de un proceso | 3 pasos | Nuevo, listo, ejecución.
big-number | El quantum | número | Diez a cien milisegundos.
recap | Para llevarse | 3 ideas | Repaso y preguntas.
"""


def deck(notes: list[str]) -> str:
    slides = "\n".join(
        f'<section class="slide"><h1 class="title">S{i}</h1>'
        + (f'<aside class="notes">{note}</aside>' if note else "")
        + "</section>"
        for i, note in enumerate(notes, start=1)
    )
    return f'<!DOCTYPE html><html data-mode="deck"><head></head><body><div id="stage">{slides}</div></body></html>'


DECK_NOTES = [
    "Hola, somos el grupo tres.",
    "",
    "Idea: Un proceso vuelve a la cola. Decir: nuevo · listo · 10–100 ms Pregunta: ¿Y si se bloquea? → sale de la cola "
    "Transición: ¿Cuánto dura el turno?",
    "",
    "Cerramos con tres ideas.",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SpeakerGuideTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.deck = self.root / "index.html"
        self.outline = self.root / "outline.txt"
        self.deck.write_text(deck(DECK_NOTES), encoding="utf-8")
        self.outline.write_text(OUTLINE, encoding="utf-8")
        self.out = self.root / "guia-expositores.html"

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *extra: str):
        return subprocess.run([sys.executable, str(TOOL), str(self.deck), str(self.outline), *extra],
                              text=True, capture_output=True, check=False)

    def test_writes_a_separate_guide_that_passes_the_guide_checker(self):
        before = digest(self.deck), digest(self.outline)
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertEqual(
            proc.stdout,
            f"copied: themes/guides/comic-guide.css\n"
            f"speaker-guide: 5 slides, 2 speakers, 1 pages -> {self.out}\n",
        )
        self.assertEqual(before, (digest(self.deck), digest(self.outline)))
        html = self.out.read_text(encoding="utf-8")
        self.assertIn('data-mode="guide"', html)
        self.assertIn('href="themes/guides/comic-guide.css"', html)
        self.assertNotIn("metro", html)
        check = subprocess.run([sys.executable, str(CHECK), str(self.out), "--mode", "guide", "--expect", "1"],
                               text=True, capture_output=True, check=False)
        self.assertEqual(check.returncode, 0, check.stdout)

    def panel(self, number: int) -> str:
        """The visible text of one slide panel, whitespace collapsed."""
        html = self.out.read_text(encoding="utf-8")
        body = re.search(rf'<section class="panel" id="s{number}">.*?</section>', html, re.S).group(0)
        return " ".join(re.sub(r"<[^>]+>", " ", body).split())

    def test_labelled_cues_fill_the_explain_panel(self):
        self.assertEqual(self.run_tool().returncode, 0)
        self.assertEqual(
            self.panel(3),
            "03 · Ciclo de un proceso 2 min · 4:00–6:00 Ana · pasa a Luis "
            "La idea Un proceso vuelve a la cola. Qué decir nuevo listo 10–100 ms "
            "Si el profe pregunta ¿Y si se bloquea? sale de la cola Transición → ¿Cuánto dura el turno?",
        )
        self.assertIn("<li>nuevo</li><li>listo</li><li>10–100 ms</li>", self.out.read_text(encoding="utf-8"))

    def test_only_a_spaced_dot_separates_cues(self):
        self.deck.write_text(deck(["Decir: A·B = C · filas por columnas", *DECK_NOTES[1:]]), encoding="utf-8")
        self.assertEqual(self.run_tool().returncode, 0)
        self.assertIn("<li>A·B = C</li><li>filas por columnas</li>", self.out.read_text(encoding="utf-8"))

    def test_a_label_may_follow_a_sentence_without_a_space(self):
        self.deck.write_text(deck(["<b>Idea:</b> uno.<b>Decir:</b> dos", *DECK_NOTES[1:]]), encoding="utf-8")
        self.assertEqual(self.run_tool().returncode, 0)
        self.assertTrue(self.panel(1).endswith("La idea uno. Qué decir dos"), self.panel(1))

    def test_the_outline_example_of_the_flow_reference_builds_a_guide(self):
        flow = (TOOLS.parent / "references" / "flow.md").read_text(encoding="utf-8")
        self.outline.write_text(re.search(r"```\n(# Estados de un proceso\n.*?)```", flow, re.S).group(1), encoding="utf-8")
        self.deck.write_text(deck(["", ""]), encoding="utf-8")
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_short_unlabelled_note_is_a_cue_and_missing_fields_are_omitted(self):
        self.assertEqual(self.run_tool().returncode, 0)
        # deck notes win over outline notes; the heading already shows the title, so no idea is printed
        self.assertEqual(
            self.panel(1),
            "01 · Planificación de procesos 2 min · 0:00–2:00 Ana "
            "Qué decir Hola, somos el grupo tres",
        )
        # the outline note fills a slide without deck notes
        self.assertIn("Qué decir Entra, dura, espera", self.panel(2))

    def test_cast_says_who_which_slides_and_how_long(self):
        self.assertEqual(self.run_tool().returncode, 0)
        html = self.out.read_text(encoding="utf-8")
        self.assertIn("2 expositores", html)
        self.assertIn('<a href="#s1"><b>Ana</b> · 3 diapositivas (1–3) · 6:00</a>', html)
        self.assertIn('<a href="#s4"><b>Luis</b> · 2 diapositivas (4–5) · 4:00</a>', html)

    def test_counts_of_one_are_singular(self):
        self.outline.write_text("# Tema\n# duration: 90 s\n# speakers: Ana\ncover | Tema | portada | Saludo\n", encoding="utf-8")
        self.deck.write_text(deck(["Saludo"]), encoding="utf-8")
        self.assertEqual(self.run_tool().returncode, 0)
        html = self.out.read_text(encoding="utf-8")
        self.assertIn("1 diapositiva · 1 expositor<", html)
        self.assertIn("<b>Ana</b> · 1 diapositiva (1) · 1:30", html)
        self.assertIn("1:30 min · 0:00–1:30", self.panel(1))

    def test_long_cue_text_is_rejected_naming_every_slide(self):
        speech = "Hola, somos el grupo tres y hoy explicamos cómo el sistema reparte la CPU."
        self.deck.write_text(deck([speech, "Decir: a · b · c · d", "Decir: cola", "Transición: " + speech, "Fin"]), encoding="utf-8")
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 1)
        lines = proc.stdout.splitlines()
        self.assertEqual(lines[:3], [
            "speaker-guide: slide 1 «Planificación de procesos»: unlabelled text has 14 words (max 6 per cue)",
            "speaker-guide: slide 2 «Qué decide el planificador»: Decir has 4 cues (max 3)",
            "speaker-guide: slide 4 «El quantum»: Transición has 14 words (max 12)",
        ])
        self.assertIn("Decir: ", lines[3])
        self.assertEqual(len(lines), 4)
        self.assertFalse(self.out.exists())
        self.assertFalse((self.root / "themes").exists())

    def test_source_references_are_not_cues(self):
        notes = ["Saludo. Fuente: spec.md §1", "Fuente: spec.md §2", "Decir: cola (Fuente: spec.md §3) Transición: seguimos", "", ""]
        self.deck.write_text(deck(notes), encoding="utf-8")
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        html = self.out.read_text(encoding="utf-8")
        self.assertNotIn("Fuente", html)
        self.assertNotIn("spec.md", html)
        self.assertIn("<li>Saludo</li>", html)
        self.assertIn("<li>Entra, dura, espera</li>", html)  # a source alone leaves the outline cue
        self.assertIn("Qué decir cola Transición → seguimos", self.panel(3))

    def test_line_breaks_in_notes_separate_labels(self):
        self.deck.write_text(deck(["Idea: Turnos cortos<br>Decir: cola", "", "", "", ""]), encoding="utf-8")
        self.assertEqual(self.run_tool().returncode, 0)
        self.assertIn("La idea Turnos cortos Qué decir cola", self.panel(1))

    @unittest.skipUnless(BROWSER, "needs a headless Chromium")
    def test_ten_minute_talk_fits_one_page(self):
        self.write_talk(10, "Idea: El turno se corta. Decir: quantum · cola Transición: ¿y después?")
        proc = self.run_tool()
        self.assertIn(" 1 pages ->", proc.stdout)
        self.assert_no_overflow(1)

    @unittest.skipUnless(BROWSER, "needs a headless Chromium")
    def test_full_panels_are_packed_without_clipping(self):
        words = "planificación administración sincronización "
        self.write_talk(20, (
            f"Idea: {words * 5} Decir: {words * 2} · {words * 2} · {words * 2} "
            f"Pregunta: {words * 4} → {words * 4} Transición: {words * 4}"
        ), title=words * 3)
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assert_no_overflow(int(re.search(r"(\d+) pages", proc.stdout).group(1)))

    def write_talk(self, count: int, note: str, title: str = "Planificación de procesos") -> None:
        self.outline.write_text(
            f"# {title}\n# duration: {count} min\n# speakers: Ana, Luis\n"
            + "big-number | Cada proceso espera su turno en cola | número | x\n" * count, encoding="utf-8")
        self.deck.write_text(deck([note] * count), encoding="utf-8")

    def assert_no_overflow(self, count: int) -> None:
        check = subprocess.run([sys.executable, str(CHECK), str(self.out), "--mode", "guide", "--expect", str(count), "--dom"],
                               text=True, capture_output=True, check=False)
        self.assertEqual(check.returncode, 0, check.stdout)

    def test_help_documents_the_cue_labels(self):
        proc = subprocess.run([sys.executable, str(TOOL), "--help"], text=True, capture_output=True, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for label in ("Idea:", "Decir:", "Pregunta:", "Transición:", "Fuente:"):
            self.assertIn(label, proc.stdout)

    def test_existing_guide_is_not_overwritten_without_force(self):
        self.out.write_text("mine", encoding="utf-8")
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, f"speaker-guide: {self.out} exists (use --force)\n")
        self.assertEqual(self.out.read_text(encoding="utf-8"), "mine")
        self.assertEqual(self.run_tool("--force").returncode, 0)
        self.assertIn("Guía de expositores", self.out.read_text(encoding="utf-8"))

    def test_slide_count_mismatch_writes_nothing(self):
        self.deck.write_text(deck(DECK_NOTES[:4]), encoding="utf-8")
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, "speaker-guide: deck has 4 slides, outline has 5\n")
        self.assertFalse(self.out.exists())
        self.assertFalse((self.root / "themes").exists())

    def test_outline_errors_are_reported_and_nothing_is_written(self):
        self.outline.write_text(OUTLINE.replace("recap |", "nope |"), encoding="utf-8")
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(proc.stdout, "outline: line 8 unknown component nope\n")
        self.assertFalse(self.out.exists())

    def test_custom_out_path(self):
        target = self.root / "ensayo" / "guia.html"
        proc = self.run_tool("--out", str(target))
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue(target.is_file())
        self.assertTrue((target.parent / "themes" / "guides" / "comic-guide.css").is_file())

    def test_reuses_the_theme_folder_the_deck_links(self):
        shared = self.root / "shared" / "themes"
        (shared / "guides").mkdir(parents=True)
        (shared / "guides" / "comic-guide.css").write_text("p { font-size: 14px; }", encoding="utf-8")
        text = deck(DECK_NOTES).replace("<head></head>", '<head><link rel="stylesheet" href="shared/themes/deck-base.css"></head>')
        self.deck.write_text(text, encoding="utf-8")
        proc = self.run_tool()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertNotIn("copied:", proc.stdout)
        self.assertFalse((self.root / "themes").exists())
        self.assertIn('href="shared/themes/guides/comic-guide.css"', self.out.read_text(encoding="utf-8"))

    def test_usage(self):
        proc = subprocess.run([sys.executable, str(TOOL), str(self.deck)], text=True, capture_output=True, check=False)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")
        self.assertIn("usage:", proc.stderr)


if __name__ == "__main__":
    unittest.main()

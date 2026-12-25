#!/usr/bin/env python3
"""Build the speaker guide (guía de expositores) for a deck: a separate guide
(guide mode, comic theme, A4 portrait 210x297 mm) with the structure of
examples/guide-templates/08-guia-explicar.html: one compact panel per slide
with who speaks, for how long, and cues to glance at, never a speech to read.

    speaker_guide.py DECK.html OUTLINE.txt [--out FILE] [--force]

Cues come from the deck slide .notes; the outline note fills a slide without
cues in the deck. Label them, in any order, on one line or several:

    Idea: one sentence. Decir: keyword · keyword · keyword
    Pregunta: likely question? → short answer Transición: line to the next slide
    Fuente: where it comes from

  Idea        max 15 words; the panel heading already shows the title
  Decir       max 3 cues separated by " · ", max 6 words each;
              text without a label counts as Decir
  Pregunta    max 25 words, answer after "→"; repeat the label for another one
  Transición  max 12 words
  Fuente      never printed; runs to the next label or the end of the note

A field the author did not supply is omitted. Longer text is a speech: the tool
names every slide to fix, writes nothing and exits 1.

Times and speakers come from tools/outline.py. The guide is written next to the
deck as guia-expositores.html unless --out is given. It links comic-guide.css
from the themes/ folder the deck already links, or copies it to themes/guides/
beside the guide. Render the PDF with tools/render.sh. Never overwrites an
existing guide without --force. Exit 1 on outline errors, a slide count
mismatch or cue text that is too long, 2 for usage.
"""

from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import sys
import textwrap
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from outline import Plan, Slide, clock, parse  # noqa: E402

SKILL = Path(__file__).resolve().parent.parent
THEME = "guides/comic-guide.css"
USAGE = "usage: speaker_guide.py DECK OUTLINE [--out FILE] [--force]"
LABEL = re.compile(r"(?:^|(?<=[\s.?!]))(Idea|Decir|Pregunta|Transici[oó]n|Fuentes?):")
MAX_WORDS = {"Idea": 15, "Pregunta": 25, "Transición": 12}
MAX_CUES = 3
MAX_CUE_WORDS = 6
FIX = (
    "speaker-guide: write cues, not a speech, e.g. "
    "Decir: 254 hosts · 4 redes Pregunta: ¿Por qué no una sola red? → no aísla (see --help)"
)
# Page packing in CSS px. Row heights are the line heights of the comic theme plus STYLE
# below; character widths are rounded up because system fonts differ between machines.
PAGE_PX = 1065  # A4 height minus page padding and footer
STYLE = """<style>
  .page { padding: 16px 26px 12px; }
  .page:not(:last-child) { break-after: page; }
  .mast { padding: 7px 110px 7px 12px; }
  .mast h1 { white-space: normal; font-size: 28px; margin-top: 6px; }
  .burst { width: 100px; height: 100px; top: -10px; }
  .intro { margin-top: 6px; padding: 5px 10px; }
  .intro a, .cont a { color: inherit; }
  .intro .txt > * { display: inline-block; margin-right: 14px; }
  .panel { margin-top: 6px; border-width: 2.5px; }
  .ph { min-height: 26px; }
  .who { margin-left: auto; padding: 0 10px; font-size: 14px; font-weight: 800; }
  .tb > div { padding: 5px 10px; }
  .tb.one { grid-template-columns: 1fr; }
  .tb.one .l { border-right: 0; }
  .kwrow { margin-top: 4px; }
  ul.kw li { border-width: 1.5px; padding: 0 7px; }
  ul.ask + .tr { margin-top: 4px; }
  .tr:first-child { margin-top: 0; }
</style>"""


class Notes(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.slides: list[str] = []
        self._depth = 0  # >0 while inside a .notes element
        self._stack: list[str] = []

    def handle_starttag(self, tag, attrs):
        classes = set((dict(attrs).get("class") or "").split())
        if "slide" in classes:
            self.slides.append("")
        if self._depth and self.slides and tag in {"br", "p", "li", "div"}:
            self.slides[-1] += " "
        if tag in {"br", "img", "hr", "input", "meta", "link", "source", "wbr"}:
            return
        self._stack.append(tag)
        if "notes" in classes or self._depth:
            self._depth += 1

    def handle_endtag(self, tag):
        if tag in self._stack:
            while self._stack:
                popped = self._stack.pop()
                if self._depth:
                    self._depth -= 1
                if popped == tag:
                    break

    def handle_data(self, data):
        if self._depth and self.slides:
            self.slides[-1] += data


def deck_notes(path: Path) -> list[str]:
    parser = Notes()
    parser.feed(path.read_text(encoding="utf-8"))
    return [re.sub(r"\s+", " ", note).strip() for note in parser.slides]


@dataclass
class Cues:
    idea: str = ""
    say: list[str] = field(default_factory=list)
    ask: list[tuple[str, str]] = field(default_factory=list)  # question, answer
    transition: str = ""
    problems: list[str] = field(default_factory=list)


def read_cues(note: str) -> Cues:
    """Split a note into its labelled fields; text before the first label is Decir."""
    cues = Cues()
    note = re.sub(r"\(Fuentes?:[^)]*\)", " ", note)
    head, *rest = LABEL.split(note)
    for label, text in [("", head), *zip(rest[::2], rest[1::2])]:
        text = " ".join(text.split())
        if not text or label.startswith("Fuente"):
            continue
        if label in ("", "Decir"):
            name = label or "unlabelled text"
            said = [cue for cue in (part.strip().rstrip(".") for part in re.split(r"(?:^|\s)·(?=\s|$)", text)) if cue]
            cues.say += said
            longest = max((len(cue.split()) for cue in said), default=0)
            if longest > MAX_CUE_WORDS:
                cues.problems.append(f"{name} has {longest} words (max {MAX_CUE_WORDS} per cue)")
            continue
        label = "Transición" if label.startswith("Transici") else label
        words = len(text.replace("→", " ").split())
        if words > MAX_WORDS[label]:
            cues.problems.append(f"{label} has {words} words (max {MAX_WORDS[label]})")
        if label == "Idea":
            cues.idea = f"{cues.idea} {text}".strip()
        elif label == "Pregunta":
            question, _, answer = text.partition("→")
            cues.ask.append((question.strip(), answer.strip()))
        else:
            cues.transition = f"{cues.transition} {text.lstrip('→ ')}".strip()
    if len(cues.say) > MAX_CUES:
        cues.problems.append(f"Decir has {len(cues.say)} cues (max {MAX_CUES})")
    return cues


def lines(text: str, char_px: float, width: float) -> int:
    return max(1, len(textwrap.wrap(text, int(width / char_px))))


def panel_px(plan: Plan, slide: Slide, cues: Cues) -> float:
    right = bool(cues.ask or cues.transition)
    left_px, right_px = (390, 294) if right else (712, 0)
    who_px = 8.6 * len(turn(plan, slide)) + 20
    head = 26 + 15.4 * (lines(f"00 · {slide.message} 0:00 min · 00:00–00:00", 9.4, 730 - who_px) - 1)
    left = 20.8 * lines(f"LA IDEA  {cues.idea}", 9, left_px) if cues.idea else 0.0
    if cues.say:
        row_px = left_px - 90
        rows, used, extra = 1, 0.0, 0
        for cue in cues.say:
            chip = min(len(cue) * 8 + 23, row_px)
            if used and used + chip > row_px:
                rows, used = rows + 1, 0.0
            used += chip
            extra += lines(cue, 8, row_px - 17) - 1
        left += 25.2 * rows + 18.2 * extra
    beside = 0.0
    if cues.ask:
        beside += 18.6
        for question, answer in cues.ask:
            beside += 8 + 18.9 * lines(question, 7.7, right_px)
            beside += 20.3 * lines(answer, 8.4, right_px - 14) if answer else 0
    if cues.transition:
        beside += 4 + 18.9 * lines(f"TRANSICIÓN    → {cues.transition}", 7.7, right_px)
    return 20 + head + max(left, beside)  # 20: margin, borders and padding


def pages(heights: list[float], first: float) -> list[list[int]]:
    """Pack slide indexes into pages by estimated height; the first page has `first` px."""
    out, current, used, budget = [], [], 0.0, first
    for index, height in enumerate(heights):
        if current and used + height > budget:
            out.append(current)
            current, used, budget = [], 0.0, PAGE_PX - 27
        current.append(index)
        used += height
    if current:
        out.append(current)
    return out


def plural(count: int, noun: str, ending: str = "s") -> str:
    return f"{count} {noun}{'' if count == 1 else ending}"


def minutes(seconds: int) -> str:
    return clock(seconds) if seconds % 60 else str(seconds // 60)


def turn(plan: Plan, slide: Slide) -> str:
    """Who speaks, and who takes over after this slide."""
    following = plan.slides[slide.number].speaker if slide.number < len(plan.slides) else slide.speaker
    return slide.speaker if following == slide.speaker else f"{slide.speaker} · pasa a {following}"


def panel(plan: Plan, slide: Slide, cues: Cues) -> str:
    e = html.escape
    seconds = slide.seconds or 0
    who = f'<p class="who">{e(turn(plan, slide))}</p>' if slide.speaker else ""
    left = f'<p class="idea"><span class="lab in">La idea</span> {e(cues.idea)}</p>' if cues.idea else ''
    if cues.say:
        left += (
            '<div class="kwrow"><span class="lab in">Qué decir</span><ul class="kw">'
            + "".join(f"<li>{e(cue)}</li>" for cue in cues.say) + "</ul></div>"
        )
    right = ""
    if cues.ask:
        right += '<span class="lab">Si el profe pregunta</span><ul class="ask">' + "".join(
            f"<li>{e(question)}{f'<b>{e(answer)}</b>' if answer else ''}</li>" for question, answer in cues.ask
        ) + "</ul>"
    if cues.transition:
        right += f'<p class="tr"><span class="lab in">Transición</span> → {e(cues.transition)}</p>'
    body = f'<div class="tb"><div class="l">{left}</div><div class="r">{right}</div></div>' if right else (
        f'<div class="tb one"><div class="l">{left}</div></div>'
    )
    return (
        f'<section class="panel" id="s{slide.number}">\n'
        f'<div class="ph"><h2 class="cap">{slide.number:02d} · {e(slide.message)}'
        f'<small class="sl">{minutes(seconds)} min · {clock(slide.start)}–{clock(slide.start + seconds)}</small></h2>{who}</div>\n'
        f"{body}\n</section>"
    )


def render(plan: Plan, cues: list[Cues], theme_href: str) -> tuple[str, int]:
    e = html.escape
    total = minutes(plan.duration if plan.duration is not None else plan.total)
    title = plan.title or "Exposición"
    cast = []
    for name in plan.speakers:
        mine = [s for s in plan.slides if s.speaker == name]
        if not mine:
            continue
        span = f"{mine[0].number}–{mine[-1].number}" if len(mine) > 1 else f"{mine[0].number}"
        cast.append(
            f'<a href="#s{mine[0].number}"><b>{e(name)}</b> · {plural(len(mine), "diapositiva")} ({span}) · '
            f"{clock(sum(s.seconds or 0 for s in mine))}</a>"
        )
    cast_html = " ".join(cast) or "<span>Sin reparto: agregá <b># speakers</b> al outline.</span>"
    counts = plural(len(plan.slides), "diapositiva")
    if plan.speakers:
        counts += f' · {plural(len(plan.speakers), "expositor", "es")}'
    points = "70,4 82,36 112,14 104,48 138,46 110,68 136,92 102,92 112,128 80,106 70,138 58,106 26,128 36,92 2,92 30,68 2,46 36,48 28,14 58,36"
    text = 'x="70" text-anchor="middle" font-family="Impact, Nimbus Sans Narrow, Arial Narrow, sans-serif" font-weight="700" fill="#fff"'
    opening = (
        f'<header class="mast" id="reparto"><p class="kicker">Guía de expositores</p><h1>{e(title)}</h1>'
        f'<svg class="burst" viewBox="0 0 140 140" role="img" aria-label="{total} min">'
        f'<polygon points="{points}" fill="#d62839" stroke="#111" stroke-width="3.5" stroke-linejoin="round"/>'
        f'<text y="76" font-size="36" {text}>{total}</text><text y="98" font-size="20" {text}>MIN</text></svg></header>\n'
        f'<div class="intro"><p class="txt"><strong>{counts}</strong> {cast_html}</p></div>'
    )
    # Each entry is unbreakable in the page, so its spaces are too when estimating the lines.
    cast_text = " ".join(re.sub("<[^>]+>", "", item).replace(" ", "\u00a0") + "\u00a0" for item in [counts, *cast])
    opening_px = 51 + 28 * lines(title, 15.5, 590) + 21 + 19.6 * lines(cast_text, 6.8, 712)
    chunks = pages([panel_px(plan, s, c) for s, c in zip(plan.slides, cues)], PAGE_PX - opening_px)
    sheets = []
    for number, chunk in enumerate(chunks, start=1):
        top = opening if number == 1 else f'<p class="cont"><a href="#reparto">Reparto</a> · desde la diapositiva {chunk[0] + 1}</p>'
        panels = "\n".join(panel(plan, plan.slides[i], cues[i]) for i in chunk)
        sheets.append(
            f'<article class="page">\n{top}\n{panels}\n'
            f"<footer><span>Guía de expositores</span><span>{number} / {len(chunks)}</span></footer>\n</article>"
        )
    doc = f"""<!DOCTYPE html>
<html lang="es" data-mode="guide">
<head>
<meta charset="utf-8">
<title>Guía de expositores · {e(title)}</title>
<link rel="stylesheet" href="{theme_href}">
{STYLE}
</head>
<body>
{chr(10).join(sheets)}
</body>
</html>
"""
    return doc, len(sheets)


def linked_theme(deck: Path, out_dir: Path) -> str | None:
    """comic-guide.css in the themes/ folder the deck already links, relative to out_dir."""
    for href in re.findall(r'<link[^>]+href="([^"]*themes/)[\w-]+\.css"', deck.read_text(encoding="utf-8")):
        if href.startswith(("http:", "https:", "//")):
            continue
        candidate = (deck.parent / href / THEME).resolve()
        if candidate.is_file():
            return os.path.relpath(candidate, out_dir.resolve()).replace(os.sep, "/")
    return None


def ensure_theme(out_dir: Path) -> list[str]:
    target = out_dir / "themes" / THEME
    if target.is_file():
        return []
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SKILL / "themes" / THEME, target)
    return [f"copied: themes/{THEME}"]


class Usage(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(USAGE, file=sys.stderr)
        sys.exit(2)


def main(argv: list[str] | None = None) -> int:
    parser = Usage(prog="speaker_guide.py", usage=USAGE.removeprefix("usage: "), description=__doc__,
                   formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deck")
    parser.add_argument("outline")
    parser.add_argument("--out")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    deck, outline = Path(args.deck), Path(args.outline)
    if not deck.is_file() or not outline.is_file():
        print(USAGE, file=sys.stderr)
        return 2
    plan = parse(outline)
    if plan.errors:
        sys.stdout.write("\n".join(plan.errors) + "\n")
        return 1
    notes = deck_notes(deck)
    if len(notes) != len(plan.slides):
        print(f"speaker-guide: deck has {len(notes)} slides, outline has {len(plan.slides)}")
        return 1
    cues = []
    for slide, note in zip(plan.slides, notes):
        own = read_cues(note)
        supplied = own.idea or own.say or own.ask or own.transition
        cues.append(own if supplied else read_cues(slide.note))
    problems = [f"speaker-guide: slide {slide.number} «{slide.message}»: {problem}"
                for slide, own in zip(plan.slides, cues) for problem in own.problems]
    if problems:
        print("\n".join([*problems, FIX]))
        return 1
    out = Path(args.out) if args.out else deck.parent / "guia-expositores.html"
    if out.exists() and not args.force:
        print(f"speaker-guide: {out} exists (use --force)")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    theme_href = linked_theme(deck, out.parent)
    copied = [] if theme_href else ensure_theme(out.parent)
    doc, count = render(plan, cues, theme_href or f"themes/{THEME}")
    out.write_text(doc, encoding="utf-8")
    report = copied + [f"speaker-guide: {len(plan.slides)} slides, {len(plan.speakers)} speakers, {count} pages -> {out}"]
    sys.stdout.write("\n".join(report) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

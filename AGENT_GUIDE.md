# Academic Slides Kit: agent and developer guide

The complete reference. The short guide for people, in Spanish with pictures, is [README.md](README.md).

Turns your material into a university presentation or a study guide, built as HTML from ready-made themes and components
and delivered as PDF. It works as a skill for coding agents such as Claude Code, Codex or Pi, and as a set of
command-line tools you can use by hand.

It takes care of the layout, the timing plan and the mechanical checks. What the slides say, and whether they are good
enough to show, stays with you.

## What it does

- **Two formats.** A *deck* to speak over (1920×1080, animated HTML plus a static PDF) and a *guide* to read alone (A4
  portrait PDF).
- **Twelve deck themes and a catalog.** 54 component files; 39 of them can be browsed in every deck theme before you
  choose.
- **An outline first.** One line per slide; a tool turns it into a plan with the start, length and speaker of each one.
- **Checks before you look.** Missing links, small text, crowded slides, overflow, and text that collides with the footer
  or leaves its frame.
- **A guide for the speakers.** Cues for each slide, generated from the speaker notes. It rejects speeches.
- **Works offline.** Fonts, icons and KaTeX are files of this repository.

This guide is in English. The examples, the catalog and the architecture documents are in Spanish; your slides can be in
any language.

## Contents

- [Requirements](#requirements)
- [First deck](#first-deck)
- [Install the skill](#install-the-skill)
- [How it works](#how-it-works): [two approvals](#two-approvals), [outline](#outline)
- [Themes and components](#themes-and-components)
- [Guides](#guides): [speaker guide](#speaker-guide)
- [Signature](#signature)
- [Course profiles](#course-profiles)
- [Tools](#tools): [export to the public kit](#export-to-the-public-kit)
- [Tests](#tests)
- [Project structure](#project-structure)
- [Contributing](#contributing)
- [Licences](#licences)

## Requirements

| Needed for | Install |
| --- | --- |
| Every tool | Python 3, without extra packages |
| PDF and `--dom` checks | Brave, Chromium or Google Chrome, on the `PATH` |
| Page thumbnails | Poppler (`pdftoppm`): `poppler-utils` on Debian and Ubuntu, `poppler` on Arch and Homebrew |
| Tests and `sync_skills.sh` | `pytest`, in a virtual environment; `pytest-xdist` is optional and runs them in parallel |
| `sync_skills.sh` | `rsync` |

It has been run on Linux with Python 3.14 and Chromium. No other versions or systems are recorded as tested.

## First deck

Clone this repository and run this from its root. A deck folder holds its own copy of the themes and assets, so it keeps
working when the kit changes.

```bash
SKILL="$PWD/skills/academic-slides-flow"
DECK="$HOME/my-first-deck"

mkdir -p "$DECK"
cp -r "$SKILL/themes" "$SKILL/assets" "$DECK/"
sed 's|"\.\./|"|g' "$SKILL/shells/deck.html" > "$DECK/index.html"   # the links now start at the deck folder

"$SKILL/tools/render.sh" "$DECK/index.html"
python3 "$SKILL/tools/check_deck.py" "$DECK/index.html" --mode deck --expect 1 --dom
```

You get `index.pdf` and one thumbnail per page beside `index.html`, and the check ends with `overflow: pass`. Open
`index.html` in a browser to present:

| Key | Does |
| --- | --- |
| Arrows, Page Up, Page Down, Space, Enter, Backspace | move between slides |
| Home, End | first and last slide |
| `F` | full screen |
| `N` | speaker notes |

Then edit `index.html`:

1. Change the theme: replace `themes/deportivo.css` with another file of [the list](#themes-and-components).
2. Add slides: open `skills/academic-slides-flow/catalog/index.html`, choose a component, and copy it from `components/`:
   its `<style>` once into `<head>`, and its `<section class="slide">` after the last slide. The comment at the top of each
   file says how to use it and what else it needs.
3. Write what you will say in the `<aside class="notes">` of each slide.
4. Render and check again, with `--expect` set to the number of slides.

For a complete talk of six slides, open `skills/academic-slides-flow/examples/deck/index.html`.

## Install the skill

```bash
python3 -m venv .venv && .venv/bin/pip install pytest pytest-xdist   # once
./scripts/sync_skills.sh                                             # dry run: shows what would change
./scripts/sync_skills.sh --apply                                     # writes the changes
```

- It copies the skill to `~/.claude/skills`, `~/.codex/skills` and `~/.pi/agent/skills`, and skips the ones that do not
  exist.
- It runs the tests, the examples and a catalog check first, also in the dry run, and copies nothing if one fails.
- When all of them pass, it records that in `.venv/sync-verified` and skips them while the skill, the script, Python,
  `pytest` and the browser stay the same, so `--apply` right after a dry run only copies. Delete that file to run them
  again.
- The installed copies are mirrors: a file edited there is overwritten, and a file that is not in this repository is
  deleted. Edit in `skills/`, then sync.

Then ask your agent for a deck or a guide and give it the subject, the sources, the duration and the destination folder.

## How it works

You choose the mode; the agent never guesses it.

| | `deck` | `guide` |
| --- | --- | --- |
| Purpose | support for a talk, one idea per slide | reading and studying alone |
| Size | 1920×1080 px | A4 portrait, 210×297 mm |
| Delivered as | animated HTML and static PDF | PDF, with its HTML |
| Smallest body text | 28 px | 10.5 pt |
| Default density | up to 3 items and 30 words per slide | no limit |

The density is a default. A slide marked `data-dense` may have up to 60 words, and `--max-items` and `--max-words` change
the limits of a whole deck.

### Two approvals

```mermaid
flowchart TD
    A["Request<br/>mode, subject, sources, duration, folder"] --> B["Theme proposed or chosen"]
    B --> C["Outline and time plan"]
    C --> D[/"APPROVAL 1: the outline"/]
    D -->|changes| C
    D -->|approved| E["Build the HTML"]
    E --> F{"Render, check<br/>and look at every slide"}
    F -->|to fix| E
    F -->|correct| G[/"APPROVAL 2: the PDF"/]
    G -->|changes| E
    G -->|approved| H["Done; for a group talk,<br/>the speaker guide"]

    classDef human fill:#fff4c2,stroke:#a80,color:#000
    class D,G human
```

A person decides twice: on the outline, before anything is built, and on the PDF. Silence is not approval, and neither is
a check that passes: the checker does not judge composition or whether the slides are any good.

Other rules the agent follows: it corrects errors in the sources and lists each correction, marks as `TIP` the terms you
did not ask for, and does not overwrite an existing deck unless you say so.

### Outline

One line per slide, with the speaker and the time optional:

```text
# Planificación de procesos
# duration: 10 min
# speakers: Ana, Luis
cover | Planificación de procesos | portada | Presentamos el tema y el grupo.
icon-row | Qué decide el planificador | 3 íconos | Entra, dura, espera. | Luis | 2:00
```

The fields are `component | message | visual | spoken note [| speaker [| m:ss]]`. `outline.py` checks the components, the
speakers and the times, and shares out the time and the speakers you leave open.

```bash
python3 skills/academic-slides-flow/tools/outline.py skills/academic-slides-flow/examples/deck/outline.txt
```

## Themes and components

A theme is *proven* once a real deck that uses it has been approved.

| Deck theme | Status | Suits |
| --- | --- | --- |
| `deportivo` | proven | energy, live demos |
| `terminal` | proven | programming, commands, networks |
| `metro-deck` | look proven in guides, new in decks | categories by colour |
| `pizarra` | experimental | maths, simulation, formulas |
| `editorial` | experimental | theory, readings |
| `bauhaus` | experimental | strong openings, key concepts |
| `cuaderno` | experimental | reviews, introductions |
| `pop` | experimental | group activities, waking up the room |
| `retro` | experimental | operating systems, history of computing |
| `plano-lavanda`, `plano-durazno`, `plano-menta` | experimental | diagrams, data models; one technical sheet in three palettes |

- **Catalog.** `skills/academic-slides-flow/catalog/index.html` opens in a browser and shows the components in each theme.
  After changing a component, a theme or the shell, regenerate it with `build_catalog.py`.
- **Tokens.** Every deck theme defines the same CSS variables (`themes/deck-base.css`), so a shared component works in all
  of them. Each accent colour stands for a category, never decoration.
- **Icons.** They are Lucide icons: `icons.py search` finds one by meaning and `icons.py sprite` prints the ones you use, to
  paste once after `<body>`.
- **Characters.** Four original ones (Pingo, Salchi, Capi and Lechu) can point at something, warn or ask a question.

## Guides

For your own study guide start from `shells/guide.html`, with the `metro` theme, in the same way as the
[first deck](#first-deck). The checker takes `--mode guide` and the number of pages in `--expect`.

There are also ready pages to edit, in `skills/academic-slides-flow/examples/`:

| Files | Theme | For |
| --- | --- | --- |
| `guide-templates/01` to `05` | `metro` | comparison, worked problem, recall practice, and rehearsing a talk alone or in a group |
| `guide-templates/06` | `metro` | one-page class sheet |
| `guide-templates/07` and `08` | `comic` | guide to teach a lesson, guide to explain in front of a class |
| `temas-a4/01` to `05` | `editorial-a4`, `plano-lavanda-a4`, `cuaderno-a4`, `terminal-a4`, `bauhaus-a4` (experimental) | explaining a finding, a set-up, observations, and rehearsing alone or in a group |

Their links assume the folder they are in: `SKILL.md` lists what to copy with each one.

### Speaker guide

For a group talk, one A4 panel per slide: who speaks, for how long, and which cues to glance at. `$SKILL` is the one of the
[first deck](#first-deck).

```bash
python3 "$SKILL/tools/speaker_guide.py" "$SKILL/examples/deck/index.html" "$SKILL/examples/deck/outline.txt" \
  --out "$HOME/speaker-guide/index.html"
"$SKILL/tools/render.sh" "$HOME/speaker-guide/index.html"
python3 "$SKILL/tools/check_deck.py" "$HOME/speaker-guide/index.html" --mode guide --expect 1 --dom
```

The cues come from the notes of each slide, with the labels `Idea:`, `Decir:`, `Pregunta:`, `Transición:` and `Fuente:`.
When a note is too long, the tool names the slide and writes nothing; `--help` shows the limits. It does not replace an
existing guide without `--force`. The notes of the example components are prose, so write your own first.

## Signature

Decks are not signed unless the user or a loaded [profile](#course-profiles) asks for it. The signature is a small portrait
of Pingo on every slide, covers and closing slides included, on screen and in the PDF. It is one attribute on the `<html>`
tag of the deck:

```html
<html lang="es" data-mode="deck" data-signature="pingo">
```

- The shell and the examples come without the attribute. Without it no portrait appears, and Pingo is still available as a
  character.
- A slide that already shows a full-size Pingo does not get the portrait. Never add a second stamp.
- `assets/anim/pingo.js` stays linked before `fit.js` in both cases: it draws the portrait only when the attribute is there.
- When it hands over a deck, the agent says whether it is signed and which profile or request decided it.

## Course profiles

Optional. A profile holds the rules of one course or your own preferences: language, allowed sources, what the teacher
expects, the signature. The skill works without any.

```bash
mkdir -p skills/academic-slides-flow/references/profiles
cp skills/academic-slides-flow/references/profile-example.md skills/academic-slides-flow/references/profiles/my-course.md
```

Edit the copy and sync the skill. Each profile says in its front matter which subject it is for:

```yaml
---
match:
  subject: Sistemas Operativos   # "*" fits every subject
---
```

How the agent loads them:

1. It opens every file in `references/profiles/` and loads each one whose `match:` fits. It does not choose by file name.
2. Several can apply together, for example a course profile and one with `subject: "*"`.
3. Their rules win over the ones of the skill, and a course profile wins over a `"*"` profile.
4. A restriction such as "only the teacher's slides as bibliography" applies only when a loaded profile says so.
5. If the folder does not exist or nothing fits, it continues without a profile.

Profiles usually name real people and courses: do not commit yours to a public repository.

## Tools

In `skills/academic-slides-flow/tools/`:

| Tool | Purpose |
| --- | --- |
| `outline.py` | checks an outline and prints the time and speaker plan |
| `render.sh` | HTML to PDF, and a thumbnail per page |
| `check_deck.py` | checks one or more decks or guides, 4 at a time; it never changes the HTML |
| `speaker_guide.py` | speaker guide from a deck and its outline |
| `icons.py` | finds icons and prints the sprite |
| `build_catalog.py` | regenerates the catalog |

`check_deck.py`, `outline.py` and `speaker_guide.py` exit with 0 when all is well, 1 when something needs fixing and 2 for
wrong usage. In the checker, `warn:` lines (empty titles, repeated components, too many dense slides) do not change the
exit code. `--dom` measures the page in the browser; without it overflow is not checked.

In `scripts/`: `sync_skills.sh` installs the skill, and `vendor_fonts.sh`, `vendor_icons.sh` and `vendor_katex.sh` rebuild
the third-party files.

### Export to the public kit

The kit is published from a private original. `export_public.sh` writes the public tree of a commit into a new folder: it
leaves out the private folders, profiles included, and writes nothing if it finds a private term. It needs lists of terms
that are only in the original, so it refuses to run in the kit. The commands, the checks before publishing and how to go
back are in [docs/operations/deploy-and-rollback.md](docs/operations/deploy-and-rollback.md) (in Spanish).

## Tests

```bash
python3 -m venv .venv && .venv/bin/pip install pytest pytest-xdist
.venv/bin/python -m pytest -q -n 4 --dist loadfile skills/academic-slides-flow/tools scripts
```

`pytest-xdist` is optional: without it, leave out `-n 4 --dist loadfile`, and `sync_skills.sh` runs the tests one by one.
Keep `--dist loadfile` with `-n`: without it each worker repeats the browser renders and the run is slower than a serial
one.

Tests that need a browser are skipped when there is none: look at the `skipped` count too. No continuous
integration runs them, so run them before opening a pull request.

## Project structure

```txt
├── README.md                      # short guide for people
├── AGENT_GUIDE.md                 # this file
├── skills/academic-slides-flow/   # the skill: the only source of the installed copies
│   ├── SKILL.md, references/      # what the agent reads; your profiles go in references/profiles/
│   ├── DESIGN.md                  # design record
│   ├── shells/                    # empty deck and guide
│   ├── themes/, components/       # look and building blocks
│   ├── catalog/                   # generated: every shared component in every deck theme
│   ├── assets/                    # fonts, icons, KaTeX, animation and fit scripts
│   ├── examples/                  # deck, guides and A4 templates
│   └── tools/                     # tools and their tests
├── scripts/                       # sync, vendoring and export
└── docs/                          # architecture, decisions and operations (in Spanish)
    └── guia/                      # pictures of the short guides and the page that draws them
```

## Contributing

Issues and pull requests are welcome.

1. Change the skill only in `skills/`.
2. If you touch a component, a theme or the shell, run `python3 skills/academic-slides-flow/tools/build_catalog.py`.
3. Run the [tests](#tests).
4. Never include real people, teachers, institutions, courses or assignments, not even in a comment.

## Licences

The kit is under the MIT licence, see [LICENSE](LICENSE). It includes third-party files under their own licences:

| Files | Licence |
| --- | --- |
| KaTeX 0.16.22, with its fonts | MIT, text in `assets/katex/LICENSE` |
| Lucide 1.56.0 | ISC, and MIT for the icons derived from Feather; text in `assets/icons/lucide/LICENSE` |
| Barlow, Graduate, Space Grotesk, IBM Plex Sans, IBM Plex Mono, Caladea, Inter, Fira Code, Iosevka Term, Noto Sans Mono | SIL OFL 1.1 |
| C059, Nimbus Sans Narrow (URW) | AGPL 3.0 with an exception for fonts embedded in PostScript or PDF files; source: <https://github.com/ArtifexSoftware/urw-base35-fonts> |
| DejaVu Sans | Bitstream Vera and Arev licences; the DejaVu changes are public domain |

The paths are relative to `skills/academic-slides-flow/`. The text of every font licence is in `assets/fonts/licenses/`:
keep that folder with the fonts when you share an HTML deck. The font files are Latin subsets in WOFF2 format.

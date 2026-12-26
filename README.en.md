# Academic Slides Kit

[Español](README.md) · **English**

Turns your material into a university presentation or a study guide: HTML built from ready-made themes and components, and PDF. It works as a skill for coding agents such as Claude Code, Codex or Pi, and as command-line tools you can use by hand.

The kit takes care of the layout, the timing and the mechanical checks. What the slides say, and whether they are ready to show, is up to you.

![A sample cover in each of the twelve deck themes](docs/guia/temas.png)

## Requirements

- Python 3, without extra packages.
- Brave, Chromium or Google Chrome, for the PDF and the overflow checks.
- Poppler (`pdftoppm`), for the thumbnails: `poppler-utils` on Debian and Ubuntu, `poppler` on Arch and Homebrew.
- `pytest` and `rsync`, only to install the skill. `pytest-xdist` is optional: it runs the tests in parallel.

It has been run on Linux, with Python 3.14 and Chromium.

## First deck

Clone this repository and run this from its root:

```bash
SKILL="$PWD/skills/academic-slides-flow"
DECK="$HOME/my-first-deck"

mkdir -p "$DECK"
cp -r "$SKILL/themes" "$SKILL/assets" "$DECK/"
sed 's|"\.\./|"|g' "$SKILL/shells/deck.html" > "$DECK/index.html"   # the links now start at the deck folder

"$SKILL/tools/render.sh" "$DECK/index.html"
python3 "$SKILL/tools/check_deck.py" "$DECK/index.html" --mode deck --expect 1 --dom
```

Open `index.html` in the browser to present; `index.pdf` is beside it. For a complete talk, open `skills/academic-slides-flow/examples/deck/index.html`.

## Install the skill

```bash
python3 -m venv .venv && .venv/bin/pip install pytest pytest-xdist   # once
./scripts/sync_skills.sh                                             # dry run
./scripts/sync_skills.sh --apply                                     # writes the changes
```

It copies the skill to `~/.claude/skills`, `~/.codex/skills` and `~/.pi/agent/skills`; it skips the folders that do not exist and replaces whatever you edited in those copies. Then ask your agent for a deck or a guide: it will consult you twice, on the outline and on the PDF.

## Documentation

- **The documentation site of this repository**, in Spanish and English: usage, themes, guides, quality and architecture (the last one in Spanish only). The link is in the *About* section on GitHub.
- [`AGENT_GUIDE.md`](AGENT_GUIDE.md): the complete reference, in English, for agents and developers.
- [`docs/`](docs/README.md): architecture, decisions and operation, in Spanish.

## Contributing

Issues and pull requests are welcome. Change the skill only in `skills/`, run the tests before opening a pull request, and do not include real people, institutions or courses. The steps are in [`en/docs/portal/contribuir.qmd`](en/docs/portal/contribuir.qmd).

## Licences

The kit is under the MIT licence: see [LICENSE](LICENSE). It includes third-party files under their own licences:

| Files | Licence |
| --- | --- |
| KaTeX 0.16.22, with its fonts | MIT; text in `assets/katex/LICENSE` |
| Lucide 1.56.0 | ISC, and MIT for the icons derived from Feather; text in `assets/icons/lucide/LICENSE` |
| Barlow, Graduate, Space Grotesk, IBM Plex Sans, IBM Plex Mono, Caladea, Inter, Fira Code, Iosevka Term, Noto Sans Mono | SIL OFL 1.1 |
| C059, Nimbus Sans Narrow (URW) | AGPL 3.0, with an exception for fonts embedded in PostScript or PDF files; source: <https://github.com/ArtifexSoftware/urw-base35-fonts> |
| DejaVu Sans | Bitstream Vera and Arev licences; the DejaVu changes are public domain |

The paths are relative to `skills/academic-slides-flow/`. The font licence texts are in `assets/fonts/licenses/`: keep that folder with the fonts when you share an HTML deck. The font files are Latin subsets in WOFF2 format.

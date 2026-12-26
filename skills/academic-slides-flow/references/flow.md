# Flow

Two gates. Do not build before gate 1. Do not claim approval before gate 2.

## Intake

Record mode (`deck` or `guide`), subject, audience, duration or term list, source files, and the destination folder. If the user did not name the mode or the folder, ask and stop. For a guide that accompanies a deck, also ask «¿Es para enseñar o para explicar?» and stop: enseñar → `examples/guide-templates/07-guia-ensenar.html`, explicar → `08-guia-explicar.html` (SKILL.md, Plantillas de guía A4).

Load every profile in `references/profiles/` whose `match:` fits the subject; `subject: "*"` fits any subject, so several profiles can apply together. Profile rules win over this skill, and a course profile wins over a `"*"` profile. A restriction such as «bibliography is the teacher slides only» applies only when a loaded profile says so. If the folder does not exist or nothing matches, continue without a profile.

To add your own, copy `references/profile-example.md` to `references/profiles/<name>.md` and edit it.

Do not overwrite an existing HTML or PDF in that folder unless the user explicitly asks.

## Theme

`deck` defaults to `deportivo` (projected, high contrast, live demo). `guide` defaults to `metro` (read alone, category color, terminal block); class, teach and explain guides (`06`–`08`) default to `comic` (`themes/guides/comic-guide.css`). Propose that default with one reason, or a better fit from the deck themes:

| Deck theme | Status | Fits |
|---|---|---|
| `deportivo` | proven | energy, live demos |
| `metro-deck` | proven look, new on decks | the metro guide look on a deck, category color |
| `pizarra` | experimental | math, simulation, formulas |
| `editorial` | experimental | theory, readings |
| `terminal` | proven | programming, commands, networks |
| `bauhaus` | experimental | strong openings, key concepts |
| `cuaderno` | experimental | reviews, intro classes |
| `pop` | experimental | waking up the room, dynamics |
| `retro` | experimental | operating systems, history of computing |
| `plano-lavanda`, `plano-durazno`, `plano-menta` | experimental | diagrams, data models, systems; one technical-sheet look, pick the palette |

Say when the proposal is experimental. If the user names a theme, use it. Do not invent another theme silently.

## Time budget

For a `deck`, turn the duration into slides: about **one slide per minute**. A 10-minute talk is about 10 slides. Note the speakers when it is a group talk.

## Gate 1 — outline

Open `catalog/index.html` (every shared deck component in every deck theme; `live-demo` is deportivo-only) so the user picks components by sight.

One line per slide or page. Components live in `components/`. Deck outlines use four fields, plus an optional speaker and time:

```
# Estados de un proceso
# duration: 10 min
# speakers: Ana, Luis
cover | Estados de un proceso | portada | Presentamos el tema y el grupo.
flow-steps | Un proceso listo espera turno de CPU | Secuencia: creación → espera → ejecución | Decir: creación · espera · ejecución Fuente: ejemplo ilustrativo, components/flow-steps.html, #ciclo; contrastar con diapositivas de la unidad. | Luis | 2:00
```

`component | message (≤ 8 words) | visual | spoken note [| speaker [| m:ss]]`. The spoken note becomes the slide `.notes` and the speaker guide: cues and answers (what to point at, the value to check), not a full spoken script, labelled as in «Speaker guide» below. A line with no `|` is still a valid one-message line. The example's source path is relative to `skills/academic-slides-flow/`: it supports the illustration, not course alignment; replace or supplement it with the actual unit source and locator.

For each content slide, draft a specific sourced point, a supporting example or evidence, and the visual's explanatory purpose. Put the source file and page/section or other locator in the outline or notes without adding fields; distinguish an illustration from evidence. Choose the existing component for that purpose, not a default icon or card. If sources are insufficient, narrow the claim, mark the gap or request evidence. Covers, section pauses and conclusions serve different roles; see `writing.md` for examples and composition review.

Review the component sequence before presenting the outline. Use `writing.md`'s variety guidance to match different content jobs to different structures; flag consecutive repetitions and a dominant diagram or card layout. Keep repetition when it helps compare like material or follow one process, explaining it in the existing spoken notes. Show a brief component-mix summary and the reasons for deliberate repeats with the outline; do not impose a component quota, change the theme per slide, or count color/icon swaps as variety. This belongs to gate 1, not a new approval gate or outline field.

Run `python3 tools/outline.py outline.txt`. It prints the plan (start, length, speaker per slide) and exits 1 on an unknown component, a bad time, an unknown speaker, or explicit times over the duration. `note:` lines (long message, slide count far from the duration) are advice. Show the plan with the outline at gate 1. Correct factual errors in the source here and list each correction before styling. Terms that are not in the user's list are `TIP`, on that line.

Stop. Wait for an explicit approval. Silence is not approval.

## Assemble

Copy into the destination, keeping this layout:

```
destination/
├── index.html          # shells/deck.html or shells/guide.html
├── themes/             # deck: deck-base.css + <theme>.css; guide: metro.css
├── assets/fonts/       # the whole directory
├── assets/anim/ assets/fit/  # deck: the shell links both
├── assets/katex/       # only when formula-hero is used
└── outline.txt         # the approved outline
```

A deck links `themes/deck-base.css` first, then `themes/<theme>.css`. Its content slides fill themselves: `assets/fit/fit.js` zooms each content block to the free space (skips `.alt`, `figure-full` and slides without a `.kicker`/`.title` child). Pick the distribution by content: `split` only for a short side header (title ≤ ~4 words); a figure with a short caption is `center`, caption under the figure. A guide links `themes/metro.css`. Font URLs inside a theme are relative to the CSS file (`../assets/fonts/`). Do not rewrite them if `themes/` and `assets/` stay siblings. Deck components use the token contract in `deck-base.css`, so they work in every deck theme. Icons are Lucide (ISC). Find the icon that names the idea with `python3 tools/icons.py search WORD`, then paste the output of `python3 tools/icons.py sprite NAME...` once after `<body>`, with exactly the icons the deck uses (`components/icon-sprite.html` is a ready default set). Never draw icons by hand. The signature is opt-in: when the user or a profile asks for it, set `data-signature="pingo"` on `<html>` and every slide carries Pingo's portrait, including in print; without the attribute the script adds nothing. Keep `assets/anim/pingo.js` linked before `fit.js` either way; adjust its relative URL with the other asset links. Do not remove it for reduced motion. For a full-size pose (`components/mascot.html`, see `characters.md`), the deck also pastes the `<svg aria-hidden="true">` block of `components/mascot-sprite.html` once after `<body>`.

Paste the component `<style>` once and the markup per item. No ad-hoc CSS. A new visual pattern becomes a file in `components/` first.

`deck`: one idea per slide, speaker notes in `.notes`, keyboard nav already in the shell (`N` notes, arrows, `?print` for PDF). The shell links `assets/anim/anim.css` and `anim.js` last: the HTML always animates (staggered entrances, count-up numbers, progress bar; add class `fx` to stagger any other element) with the motion character the theme declares in `--motion`, while `?print` and reduced-motion show the final static state, so the PDF never loses content. A deck is always delivered as that animated `index.html` plus `index.pdf`; do not make a separate animated copy. `guide`: map links to cards, quiz links to answers, spaced-review page for days 1/3/7/14 when the user asked for a study guide.

## Render and check

From the skill directory:

```
tools/render.sh destination/index.html
python3 tools/check_deck.py destination/index.html --mode deck|guide --outline destination/outline.txt --dom
```

In `deck` mode the checker reports per-slide item and word counts, marking `data-dense` slides; a slide above 3 items or 30 words fails. `data-dense` lifts that only up to 60 words (or `--max-words`, if higher); numbers in table and matrix cells are not words. It also fails content over the footer or text outside its figure frame, and prints `warn:` lines for titles that state no point, repeated components and more than 25 % dense slides: fix each one or justify it at gate 2. Add `--max-items N` / `--max-words N` only when the user asked for a denser deck. Guides have no density report. A class sheet (`examples/guide-templates/06-hoja-clase.html`) keeps its budget by hand: one row per slide, 1 page per ~2 h session (2 with a solucionario). A teaching guide (`07`): ~2 pages per 2 h session, plus a dictation or solucionario page if needed. An explaining guide (`08`): 1 page per ~10 min talk. An image with `alt=""` counts as background and may sit under the footer. A label across the border of a figure fails too: put it inside the frame.

For both modes, `--dom` checks page-boundary overflow; in `deck` mode also content over the footer and text outside its bordered figure. It does not see other overlaps, composition, or visual quality: check the PNGs.

`check_deck.py` writes findings to stdout and does not modify the HTML. To check several decks with the same mode and count, pass them all in one call (`check_deck.py a.html b.html …`) instead of looping: it runs 4 at a time and prints each result after `== PATH`. Exit 0 is required before showing the PDF. Then look at every slide at ≥ 640 px wide, in the live HTML (screen mode, e.g. `chromium --headless=new --window-size=1280,720 --virtual-time-budget=6000 --screenshot=/tmp/s05.png "file://…/index.html#5"`) and in the PDF (the render thumbnails are 720 px wide), not only a contact sheet: no clipped characters or text, no squeezed side title, no content stranded in a corner. Then look at them as a sequence for hierarchy, legibility, evidence, visual fit and component diversity. Check that the content slides do not repeat the same diagram or card grid for unrelated information jobs; covers and pauses do not compensate for a monotonous body. Preserve intentional repetition justified in the outline. Keep whitespace that focuses or separates; fix content that looks stranded or unsupported, overflow and empty pages. Do not fill space with decoration or enforce occupancy or word minima. A checker pass is neither a composition judgment nor visual approval.

## Gate 2 — visual review

Open the PDF in the user's viewer, detached so the session does not block:

```
setsid -f xdg-open destination/index.pdf >/dev/null 2>&1
```

Every document handed over for review (deck, guide, speaker guide, any revision) is opened this way, not only named. Then give the PDF path and the checker stdout. Stop. Only an explicit review continues.

## Speaker guide (guía de expositores)

For a group talk, after gate 2, build the speaker guide as its own document, never as an overlay inside the deck:

```
python3 tools/speaker_guide.py destination/index.html destination/outline.txt
tools/render.sh destination/guia-expositores.html
python3 tools/check_deck.py destination/guia-expositores.html --mode guide --expect N --dom
```

It is a `guide` (theme `comic`, A4 portrait 210×297 mm, like every guide) with the panels of `08-guia-explicar.html`: idea, cues, likely question, transition and time. Budget: about 1 page per 10 minutes. The panels come from the slide `.notes`; the outline note fills a slide without them. Label the cues:

```
Idea: one sentence. Decir: cue · cue · cue Pregunta: ¿…? → answer Transición: one line Fuente: spec.md §1
```

Omit any label without content; do not repeat the title as `Idea`. `Fuente` is never printed, so put it last. The tool exits 1 and names the slides whose text is a speech; shorten those notes, never bypass it. Limits: `speaker_guide.py --help`. N is the page count the tool prints. It refuses to overwrite an existing guide without `--force`.

## Harvest

If the user praises one element, extract it into `components/` (or tokens into `themes/`) and say in the component comment what it is for. Do not name a person, a course or a real deck there.

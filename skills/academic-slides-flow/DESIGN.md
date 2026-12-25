# academic-slides-flow — design record

Status: MVP implemented 2026-10-09. Visual components, nine deck themes,
outline time budget and speaker guide added 2026-10-13. `SKILL.md` is the
runtime contract; this file stays the design record.

## Goal

Produce university **presentation decks** and **study guides** with a consistent,
proven visual style, reusing themes and components that already worked in class
instead of designing from scratch each time.

Sibling of `academic-report-flow`, but deliberately lighter: a deck fails by being
messy or inconsistent, not by lacking citations. No rubric TDD, no judge loop.

## Two deliverable modes

| | `deck` (exposición) | `guide` (guía de estudio) |
|---|---|---|
| Purpose | Projected, spoken over | Read alone, reviewed for exams |
| Density | Low: one idea per slide | High: cards, tables, quiz |
| Canvas | 1920×1080 px | A4 portrait, 210×297 mm |
| Interaction | Keyboard nav, speaker notes (`N`), live demos | Internal PDF links: map → card, question ↔ answer |
| Companion | `guia-expositores` (who says what, timing) | Spaced-review sheet (days 1/3/7/14) |
| Output | always both: animated `.html` (present, `assets/anim/`) + static `.pdf` (`?print`) | `.pdf` (+ source `.html`) |

## Proven references (the "models that already worked")

1. **Theme `deportivo`** — taken from a deck presented in class and loved by the class.
   - Fonts: Barlow (text), Barlow 800 slanted (display); local in `assets/fonts/` (works offline).
   - Tokens: `--blue #3D6BFF`, `--blue-l #7395FF`, `--yellow #FFD600`, `--gold #D9A800`,
     `--coal #131316`, `--ink #17181C`, `--paper #F4F4F7`, `--muted #6B6E7A`.
   - Slide variants: `slide`, `slide dark`, `slide blue`, `slide yellow`.
   - Wins: live simulations with configurable seed, speaker notes, keyboard
     nav, `?print` mode for PDF, separate presenter guide.
2. **Theme `metro`** — taken from a study guide on computer networks. Its reader loved the
   typography, order, and the terminal/code block.
   - Fonts: Space Grotesk (display), IBM Plex Sans (text), IBM Plex Mono (code/labels).
   - Tokens: `--paper #F3EFE6`, `--paper-2 #E9E3D6`, `--ink #1B1B1F`, `--muted #6A665E`,
     `--rule #CFC7B6`; four category colors `--a #E4572E`, `--b #1F9E8F`,
     `--c #6C4FD1`, `--d #E9A21B`.
   - Wins: category color = meaning, metro-map index, mono kickers, numbered steps.

## Deck themes and the token contract (2026-10-13)

Deck themes sit on `themes/deck-base.css`, which owns the deck chrome (stage,
slide, notes, print) and reads only tokens:

| Token | Meaning |
|---|---|
| `--bg` `--fg` `--muted` | slide surface, text, secondary text |
| `--a1` `--a2` `--a3` | three named accents (category colors) |
| `--alt-bg` `--alt-fg` | inverse slide (`.slide.alt`): cover, section, question |
| `--display` `--body` `--mono` | font stacks |
| `--dw` `--tt` `--ls` | display weight, title transform, title tracking |

A theme file sets the tokens and its decoration. Deck components style
themselves with `:where(...)` selectors (specificity 0) and tokens only, so any
theme can override them and every component works in every deck theme.

| Theme | Status | Origin |
|---|---|---|
| `deportivo` | proven | a deck presented in class (self-contained; maps its tokens to the contract) |
| `metro-deck` | proven look | the metro guide palette on the deck canvas |
| `terminal` | proven | a programming deck approved at gate 2 |
| `pizarra`, `editorial`, `bauhaus`, `cuaderno`, `pop`, `retro` | experimental | picked by the user from a board of proposals |
| `plano-lavanda`, `plano-durazno`, `plano-menta` | experimental | the Plano technical-sheet direction in three soft palettes; no grid, no near-black ink |

An experimental theme becomes proven when a real deck in it passes gate 2.
`metro.css` remains the standard study guide theme; the generated speaker guide uses `guides/comic-guide.css`.

## Terminal A4 rehearsal sheet

`themes/guides/terminal-guide.css` implements the selected
board in `examples/temas-a4/04-terminal.html`. It is independent of the Terminal
deck, Metro, and the speaker guide generator. The theme is opt-in via
`body.terminal-guide`; `tg-*` classes distinguish the status strip and readout
panel from the timed cues, spoken beats, pauses, closing emphasis, and footer.
The palette shares `--bg`, `--fg`, `--muted`, and `--a1` with the Terminal deck;
`--paper` and `--ink` define the script surface. Print uses a named A4 page
and switches to monochrome without losing the cue hierarchy.

The example links `../../themes/guides/terminal-guide.css` in the skill tree. For an
offline delivery, copy the HTML to the destination root and the CSS into its
`themes/guides/` folder, then change the link to `themes/guides/terminal-guide.css`. No other
stylesheets, font files, or network resources are required.

## Visual deck components (2026-10-13)

Default density: 3 items and 30 words per slide (raised from 20 after a real deck: guiding text, not bare labels), checked by `check_deck.py`;
`data-dense` (up to 60 words) or `--max-items` / `--max-words` lift it when the user or the
content needs more. New components, all deck, all themes: `big-number`,
`icon-row` (Lucide icons in color tiles; `icon-sprite` default set, `tools/icons.py` for any of 1,879 icons), `flow-steps`, `question-hook`,
`recap`, `figure-full`, `formula-hero` (local KaTeX). `cover` and
`section-divider` gained a token-based deck variant.

The catalog also includes ten patterns harvested from a real class deck: `avatar-cards`,
`block-opener`, `demo-script`, `evidence-frame`, `pipeline-flow`,
`rail-timeline`, `scatter-cards`, `sheet-frame`, `stair-steps`, and
`stat-hero`. They follow the original twelve catalog components.

## Deck identity, layouts and motion (2026-12-10)

- **Flat themes.** The twelve deck themes have no gradient fills or glows (hard-stop
  stripes and pattern textures are allowed); typography and color were refined per
  theme. Color stays meaning: `--a1` `--a2` `--a3` are categories, never decoration.
- **Distributions.** `deck-base.css` anchors the header (kicker, title, lead) at the
  same top position on content slides and centers the content in the remaining space,
  so the title never jumps between slides. Modifiers on `.slide`: `split` (header
  column 38 % left, one content element right), `split rev`, `center`. `.alt` stays
  centered. Every component header names the distributions it supports, and the
  catalog never shows more than two consecutive slides with the same one.
- **Per-theme identity.** Each theme gives the shared components its own panel,
  marker, code block, kicker, figure stroke and page-foot language, through
  tokens and theme selectors; components keep `:where()` styles.
- **Motion.** Each theme declares `--motion` on `:root`; `anim.js` copies it to
  `body[data-motion]` and `anim.css` implements the variant (missing or unknown =
  default motion). Print (`?print`) and `prefers-reduced-motion` show the final state.

  | `--motion` | Theme | Character |
  |---|---|---|
  | `sweep` | deportivo | fast skewed slide-in, like a broadcast graphic |
  | `line` | metro-deck | items rise while the bottom stripe draws |
  | `type` | terminal | text typed in steps; the title cursor blinks |
  | `chalk` | pizarra | each line written left to right in strokes |
  | `fade` | editorial | slow fade with a small rise; the top rule draws first |
  | `shape` | bauhaus | items from alternating sides; disc and bar build the page |
  | `ink` | cuaderno | pen-stroke wipe |
  | `pop` | pop | elastic overshoot; panels snap into place |
  | `window` | retro | the window opens from the top; content rolls down inside |
  | `plot` | plano-lavanda, plano-durazno, plano-menta | crop marks and frame first; parts slide in mechanically |

  The layer also draws SVG strokes, grows bars, rings and progress fills, counts
  numbers up and staggers the items of every deck component.
- **Charts.** `chart-bars` (vertical columns, baseline, value labels, one highlighted
  bar, optional callout) and `chart-line` (1–2 series, dashed reference line, one
  annotated point) use HTML/inline SVG and tokens only, with their own screen-only
  animation.
- **Paired observations.** `chart-slope` connects the same entities at two moments on a common scale. Use `references/data-visualization.md` to distinguish paired change from a time series.
- **Explanatory motion.** `trace-steps` lets the presenter focus on successive events in a diagram. Keep the full sequence readable without interaction in print. See `references/visual-direction.md` for composition and motion choices.
- **Mechanisms.** `cache-route` follows a request through the parts it actually visits. `binary-search` magnifies the surviving sorted interval so each comparison shows exactly which candidates disappear. Keep the data, route and decision consistent with the course example; do not reuse a mechanism as unrelated decoration.
- **Characters.** An original cast (`references/characters.md`): Pingo (penguin with a
  scarf, main guide), Salchi (dachshund whose length is the talk progress), Capi
  (capybara, calm recap and pauses), Lechu (owl, definitions). Flat, few shapes, token
  colors, used to signal (persona effect; pointing aids learning; realism lowers it).
  Existing characters such as Snoopy/Peanuts or Tux are not reproduced or imitated;
  requests for them are served with this cast.
- The catalog now also includes `cycle-grid`, `nested-rings`, `quiz-choice`,
  `chart-bars`, `chart-line`, `mascot`, `chart-slope`, `trace-steps`, `cache-route` and `binary-search`, followed by the seven-slide scheduling example (39 components; see `references/visual-direction.md`); `build_catalog.py` pastes
  the icon and mascot sprites after `<body>`.

## Fill layout and characters inside (2026-12-11)

Proven on real decks whose slides looked empty,
with clipped characters and titles squeezed into the side column.

- **Fill.** `assets/fit/fit.js`, linked by the shell, wraps the content block of each content slide
  (every child but `.kicker .title .lead .notes .foot .mascot .mascot-say`) in `.fit` and zooms it
  (CSS `zoom`, binary search 0.6–1.6) to the largest size that keeps every child inside the slide
  padding. It runs after load and `document.fonts.ready`, with animations off while measuring, on
  screen and in `?print`. Skipped: `.alt`, `figure-full`, and slides without a `.kicker`/`.title`
  child (own layout, e.g. `block-split`).
- **Overflow checks that proved necessary.** The wrap's `scrollWidth` may exceed its width by 8 px
  (tilted cuaderno cards poke out ~2 px); only descendants whose `overflow` is not `visible` are
  checked for `scrollWidth` (flow-steps arrows are `::after` outside their `li`); code lines must stay
  inside the code-block padding (text in the padding is invisible to `scrollWidth`).
- **Components inside `.fit`.** `calc-rows` columns follow the content (`auto 1fr auto`, row as wide
  as the longest); the annotated code block is one `minmax(max-content, 1fr)` grid column (not
  `minmax(100%, max-content)`, which collapses to 100%), the code keeps its width
  (`auto minmax(300px, 1fr)`) and notes are 34 px.
- **Characters inside.** Placement `mascot in` + `.slide.has-mascot` (right gutter) is the default;
  `peek-r`/`peek-b` stay for decks that use them, only where the edge cut reads as intended. The signature is opt-in: with `data-signature="pingo"` on `<html>`, asked by the user or a profile, `assets/anim/pingo.js` adds a compact Pingo portrait to every slide without a full-size Pingo; without the attribute it adds nothing. Reserve full poses for covers, pauses, quizzes, recaps and key reveals.
- **Distributions.** `split`/`split rev` only for a short side header (title ≤ ~4 words, never a long
  title in the 38 % column); a figure with a short caption uses `center`, caption under the figure.
- **Review.** Every slide at ≥ 640 px wide, in the live HTML (screen) and in the PDF, not only thumbnails.

## Flow tools (2026-10-13)

- `tools/build_catalog.py` → `catalog/<theme>.html` + `catalog/index.html`, so
  components are picked by sight at gate 1.
- `tools/outline.py` → reads `component | message | visual | spoken note
  [| speaker [| m:ss]]` plus `# duration:` / `# speakers:` and prints the
  time and speaker plan (about one slide per minute).
- `tools/speaker_guide.py` → the guía de expositores as a separate guide
  document (comic theme, `08` panels): who speaks, which slide, how long, cues.

## Folder layout (original MVP target)

```
academic-slides-flow/
├── SKILL.md                  # activation, flow, hard rules (≤ 80 lines)
├── themes/
│   ├── deportivo.css         # tokens + base slide variants
│   ├── metro.css
│   └── guides/terminal-guide.css   # Terminal A4 cue sheet
├── components/               # one HTML snippet + CSS per proven pattern
│   ├── cover.html
│   ├── section-divider.html
│   ├── terminal-block.html   # command + highlighted output + concept tags (favorite)
│   ├── concept-card.html     # definition + "Imaginalo" analogy + "Ojo" trap
│   ├── vs-pair.html          # A vs B + one-line rule
│   ├── timeline-steps.html   # numbered journey/process
│   ├── metro-index.html      # clickable map of topics
│   ├── quiz-linked.html      # question ↔ answer anchors
│   ├── live-demo.html        # seeded simulation widget (deck only)
│   └── nav-footer.html
├── shells/
│   ├── deck.html             # keyboard nav, notes overlay, ?print mode
│   └── guide.html            # @page A4 portrait (210x297mm), anchors
├── tools/
│   ├── render.sh             # Brave/Chrome headless → PDF, then pdftoppm thumbnails
│   └── check_deck.py         # mechanical checks (see Hard rules)
└── references/
    ├── flow.md               # step-by-step for each mode
    ├── writing.md            # tone, density, "extra" marking
    ├── profile-example.md    # format of a course profile, invented data
    └── profiles/             # your own profiles (optional)
```

## Flow (two human gates only)

1. **Intake** — mode (`deck`/`guide`), subject, topic, audience, duration or term list,
   source material (teacher slides, video notes). Load every matching profile
   from `references/profiles/`, if any.
2. **Theme** — propose one theme with a reason; the user may pick another.
   Never invent a new theme silently: a new theme is an explicit experiment.
3. **Outline → GATE 1** — one line per slide/page: component + key message.
   Correct factual errors in the source material here and list them for the user.
4. **Build** — assemble shell + theme + components. No ad-hoc CSS outside the
   theme unless it becomes a new component.
5. **Render + self-check** — `tools/render.sh`, then `check_deck.py`, then look at every
   slide at ≥ 640 px in the live HTML and the PDF; fix overflow, clipping and empty pages before showing anything.
6. **Visual review → GATE 2** — the user reviews the PDF.
7. **Harvest** — if the user praises a specific element, extract it into
   `components/` (or tokens into `themes/`) and note what it is for. This is
   how the library grows.

## Hard rules (lessons already paid for)

- Body text ≥ 10.5 pt on the A4 portrait guide canvas; ≥ 28 px on 1920×1080 decks.
  Smaller text leaves pages visually empty.
- Color is never decorative: every accent maps to a category the reader can name.
- Terms or concepts not in the user's source list are marked `TIP`/extra.
- Fonts are local (`assets/fonts/`); never depend on Google Fonts at render time.
- PDF must keep internal links (Chromium headless preserves `<a href="#id">`).
- Correct inaccurate source definitions before styling them; flag each correction.
- Artifact language follows the course profile or the course repo `AGENTS.md`.
- Course-specific rules from profiles win (e.g. bibliography = the teacher's slides only).

## `check_deck.py` (MVP scope)

- Page/slide count matches the approved outline.
- `--dom`: page-boundary overflow via headless DOM bounding boxes on the settled layout (fonts loaded, content fitted, entrance animations and transitions disabled); in decks also content over the footer and text outside its bordered figure, not other overlaps, composition, or visual quality. Runs Brave, or the first installed Chromium (`chromium`, `google-chrome-stable`, `google-chrome`); `tools/render.sh` uses the same order.
- Deck density: per-slide item and word counts, with a 60-word ceiling for `data-dense`; warnings for empty titles, repeated components and too many dense slides; no density report for guides.
- Minimum font size per mode.
- Every `href="#x"` has a matching `id="x"`.
- Fonts resolved locally (no `fonts.googleapis.com` in the HTML).

## Out of scope for the MVP

- PPTX export (add later via a separate converter if a teacher demands it).
- Automatic image generation; use `academic-visual-builder` when figures are needed.
- New themes beyond the nine deck themes and the metro guide theme.

## MVP implementation order (done 2026-10-09)

1. Extract `deportivo.css` and `metro.css` from the two source files.
2. Extract components, starting with `terminal-block`, `concept-card`, `vs-pair`.
3. Build `shells/guide.html` and rebuild the source guide from components (proof of parity).
4. Build `shells/deck.html` from the source deck and rebuild one slide set.
5. Write `render.sh` and `check_deck.py`.
6. Write `SKILL.md` (use `skill-creator`), then register via `skill-registry`.

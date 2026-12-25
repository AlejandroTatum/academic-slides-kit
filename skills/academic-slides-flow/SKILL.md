---
name: academic-slides-flow
description: "Trigger: diapositivas, slides, deck, exposición, guía de estudio, study guide. Build university decks and study guides from proven themes."
license: MIT
metadata:
  author: "academic-slides-kit contributors"
  version: "1.0"
---

## Activation Contract

Use when creating or revising a university presentation deck or study guide. Do not use for reports, exercises, or figures alone (`academic-report-flow`, `academic-visual-builder`).

The user chooses the mode: `deck` (spoken, 1920×1080) or `guide` (read alone, A4 portrait 210×297 mm). Never infer it. Fixed formats: every guide, including the speaker guide, is A4 portrait; every deck is delivered as an animated `.html` plus a static `.pdf`.

## Hard Rules

- Two human gates only: approved outline, then visual review of the PDF. Silence is not approval.
- Deck themes: proven `deportivo`, `terminal`; `metro-deck` (proven metro look, new on decks); experimental `pizarra`, `editorial`, `bauhaus`, `cuaderno`, `pop`, `retro`, `plano-lavanda`, `plano-durazno`, `plano-menta`. Guide themes: proven `comic` (default for the class, teach and explain guides `06`–`08`) and `metro`; experimental `editorial-a4`, `plano-lavanda-a4`, `cuaderno-a4`, `terminal-a4`, `bauhaus-a4` (independent of the deck themes). Propose one with a reason; say when it is experimental. Any other theme is an explicit experiment, never a silent invention.
- Body text is ≥ 10.5 pt on guides and ≥ 28 px on decks. Every accent maps to a category the reader can name.
- Decks are visual. On content slides, make the title a specific source-grounded point, support it with relevant evidence or an example, and choose a visual and composition for what they explain. Covers, section pauses and conclusions have different jobs; see `references/writing.md`. Default: ≤ 3 items and ≤ 30 words per slide, as guiding text (title, one `.lead` line, a short `.desc` per item); speaker cues and answers go in `.notes`. It is a default, not a limit: when the user or the content needs more, mark the slide `data-dense` (up to 60 words) or run the checker with `--max-items` / `--max-words` (`references/writing.md`).
- At outline review, explain the component mix and deliberate repeats. Repeat a structure for comparable cases, not to turn every topic into three cards. Choose one theme whose visual language fits the material; changing icons or colors is not a change of structure. See `references/writing.md`.
- At visual review, scan the sequence for repetitive compositions. Then cover each content slide's title. What detail supports the claim? Point to it: the same request ID in two records, a bend in a curve, a term that cancels. If the graphic fits any topic unchanged, replace it with evidence or remove it. Restore the title and cut any caption that just repeats it. Keep the theme's signature, not decorative controls that compete with the evidence.
- Mark terms absent from the user's source list as `TIP`. Correct inaccurate source definitions before styling them, and list each correction.
- Fonts are local files. Never use `fonts.googleapis.com`. Run `tools/render.sh` and `tools/check_deck.py` before showing work.
- Do not overwrite an existing deck or guide unless the user explicitly asks.
- If `references/profiles/` exists, open every file in it and load each one whose `match:` fits; `subject: "*"` fits every subject. Do not choose by file name. Profile rules win.
- Artifact language follows the course profile or the course repo.

## Deck Composition

- Distributions (class on `.slide`, `themes/deck-base.css`): default `top` keeps the header (kicker, title, lead) at the same position on every slide and centers the content below; `split` puts the header in a left column (38 %) and ONE content element right (wrap several in a `<div>`); `split rev` mirrors it; `center` is for a question, a number or a formula, and for a figure with a short caption (kicker, title, figure, caption on one axis; the caption goes under the figure, not under the title). `split` / `split rev` only when the content needs a side header: never a title longer than ~4 words in the 38 % column. `.slide.alt` (cover, section, question) stays centered. Each component's header comment names the distributions it supports; avoid more than two consecutive slides with the same one.
- Fill: `assets/fit/fit.js` (linked by the shell) zooms the content block of every content slide to fill the free space without overflow, on screen and in the PDF; `.alt`, `figure-full` and slides without a `.kicker`/`.title` child keep their own layout.
- Charts: `chart-bars` (3–7 categories, one `.hi` bar, value labels, the scale named in `.unit`; `split` with 3–5 bars), `chart-line` (1–2 series, a dashed reference line, one annotated point; `top` only) and `chart-slope` (paired observations at two moments on the same scale). HTML/SVG and tokens, no library; they animate on screen and print as the final chart.
- For a mechanism, show what changes. Prefer `trace-steps` for events between two actors and the wait between them, `cache-route` for the path a cache hit skips, or `binary-search` for a shrinking interval in sorted data. Use `flow-steps` or `pipeline-flow` only if the order or stages themselves are the lesson. Rehearse the focus changes at speaking pace; keep the entire explanation legible in print.
- For an illustrated talk, see catalog slides 33–39 as a sequence (`references/visual-direction.md`). Pair `editorial-cover` with `visual-close` when the ending answers the opening question. Use `illustrated-timeline` for elapsed time, `ready-queue` for a queue operation, `schedule-compare` for two schedules on one clock, `chart-dumbbell` for paired differences and `math-transform` for a worked derivation. Choose by task, not as a mandatory template.
- Other structures: `cycle-grid` (a four-step loop that repeats), `nested-rings` (concepts that contain each other), `quiz-choice` (the audience answers A–D; `?print` hides the answer, so the key goes in `.notes`).
- Openers: `cover` and `question-hook` with `has-mascot` (Pingo greets, then wonders with the class; `.ask-cue` tells the audience what to answer) and `section-divider` with `.sec-path`, the same row of sections on every divider with only the current mark moving. Long cover titles (over 4 words or 13 letters per word) drop `.xl`.
- Close with `recap` + `recap-close`: three short claims with one key word each, and full-size Pingo asking for questions.
- `deck-case-map`, `pipeline-flow`, `stair-steps`, `icon-row`, `flow-steps`, `big-number` and `deck-compare` carry a drawing of the idea (actors, a traveling envelope, solid steps, a scene, states with a way back, a scale, the same axis on both sides): redraw it for the slide's own subject, or leave the drawing out; never keep the example's drawing on another topic.
- Accents: fill shapes with `--a1/2/3`, write text with `--a1-ink/--a2-ink/--a3-ink`; a component that sets `--k` inline sets `--k-ink` too.
- Signature (opt-in): only when the user or a profile asks for it, set `data-signature="pingo"` on `<html>`; every slide then carries a small Pingo portrait, including covers, pauses and closing slides, in HTML and PDF. When a full-size Pingo already signals, it replaces the portrait. Never add a second stamp. Without the attribute the deck is unsigned; Pingo stays available as a character. For expressive poses, read `references/characters.md` and use `components/mascot.html` with `components/mascot-sprite.html` pasted once after `<body>`. Prefer Pingo; use at most one full-size character per slide (point, warn, ask, define or close). Default placement `in` (`.slide.has-mascot`): the character stands whole inside the slide; `peek-r`/`peek-b` only where the edge cut clearly reads as intended. Never copy or imitate existing characters (Snoopy, Peanuts, Tux…); serve such requests with this cast.
- Motion: each deck theme declares `--motion` (deportivo `sweep`, metro-deck `line`, terminal `type`, pizarra `chalk`, editorial `fade`, bauhaus `shape`, cuaderno `ink`, pop `pop`, retro `window`, plano-* `plot`); `assets/anim/` reads it. Print and reduced motion always show the final static state.

## Decision Gates

| Situation | Action |
|---|---|
| Mode or destination missing | Stop and ask. |
| Guide that accompanies a deck | Ask «¿Es para enseñar o para explicar?» and stop; never infer it. |
| User names a theme | Use it. |
| No theme named | Propose one with a reason; wait for accept or switch. |
| Outline not approved | Stop at gate 1. |
| Checker fails | Fix before showing the PDF. |
| PDF ready for review | Open it in the viewer (`setsid -f xdg-open FILE.pdf`), then stop at gate 2. |
| User praises an element | Harvest it into `components/` of the source repo of this skill, say in its comment what it is for, then run `scripts/sync_skills.sh --apply`; never into a runtime copy, which the sync overwrites. |

## Execution Steps

1. Read `references/flow.md` and every matching profile, if any.
2. Intake: mode, subject, audience, duration or term list, sources, destination folder.
3. Deck: turn the duration into slides (about 1 per minute). Read `references/writing.md` and `references/visual-direction.md`. Propose the theme. Show `catalog/index.html` so the user picks components by sight. For quantitative claims, use `references/data-visualization.md` to choose the comparison before the chart.
4. Draft the outline (`component | message | visual | spoken note [| speaker [| m:ss]]`), run `tools/outline.py`, then read just the titles in order. Repair missing links, vague claims and unsupported conclusions. Review the component mix and repeated structures. Show the outline + plan and a brief diversity rationale. For decks, compare three compositions of one representative content slide at this same review and recommend one. Stop for gate 1.
5. Copy the shell, `themes/deck-base.css` + the theme (or `metro.css` for a Metro guide; for an experimental A4 guide, follow its copy instructions below), `assets/fonts/`, `assets/anim/` and `assets/fit/` for a deck (the shell links both; never ship an unanimated deck HTML or a separate animated copy), `assets/katex/` if a formula is used, and the components into the destination. No ad-hoc CSS unless it becomes a component. For a deck, new or revised, set `data-signature="pingo"` on `<html>` when a loaded profile or the user asks for the signature; the shell and the examples come without it.
6. Run `tools/render.sh` and `tools/check_deck.py --mode … --outline … --dom`. Look at every slide at ≥ 640 px wide, in the live HTML (screen mode) and in the PDF, not only thumbnails or a contact sheet; then as a sequence for structural diversity, hierarchy, purposeful whitespace and content fit. For a deck, rehearse each reveal in order: the audience should know where to look and the static version should explain the same result without interaction. In a signed deck, check that Pingo appears once per slide without covering text, data or page numbers; in an unsigned deck, that no portrait appears. Fix accidental emptiness, overflow, clipped characters or text, a squeezed side title, empty pages, and density without filling space for its own sake.
7. Open the PDF in the user's viewer (`setsid -f xdg-open destination/index.pdf`), give the HTML (animated) and PDF paths. Stop for gate 2.
8. Group talk: build the speaker guide with `tools/speaker_guide.py` as a separate guide (comic theme, `08` panels; write `.notes` as labelled cues, `references/flow.md`), or adapt `bauhaus-a4` manually if approved; render, check and open it for review.
9. If praised, harvest the element; a praised experimental theme becomes proven.

## Plantillas de guía A4

Antes de armar una guía que acompaña un mazo, preguntá «¿Es para enseñar o para explicar?» y esperá la respuesta; nunca la infieras. Enseñar = vos das clase a alguien, como una tutoría → `07-guia-ensenar.html`. Explicar = exponés ante el profe y la clase → `08-guia-explicar.html`. `06-hoja-clase.html` queda como hoja opcional de una página para tener a mano durante la clase.

- `07-guia-ensenar.html` (cómic): un panel por tema de la clase. Encabezado: tema · tramo de tiempo · diapos. La idea (1 frase) · Cómo lo explico (3 pasos numerados: dibujo, analogía, ejemplo) · Pregúntale (pregunta → respuesta en su propia línea) · Si no le sale (recuadro punteado) · Respuestas por diapo; las matrices van como `.mx`, nunca como listas `[[…]]`. Presupuesto: ~2 páginas por sesión de 2 h, más una de dictado o solucionario si hace falta.
- `08-guia-explicar.html` (cómic): un panel compacto por diapositiva. La idea (1 frase) · Qué decir (2–3 palabras clave, nunca frases para leer) · Si el profe pregunta (pregunta probable → respuesta corta) · Transición (una línea hacia la siguiente) · Tiempo (minutos · reloj) en el encabezado. Presupuesto: 1 página por exposición de ~10 min.

El tema por defecto de `06`–`08` es cómic (`themes/guides/comic-guide.css`); Metro sigue disponible si el usuario lo pide. Para cómic, copiá `themes/guides/comic-guide.css` a `themes/guides/` dentro de la entrega y, si el HTML queda en la raíz, cambiá su `href` de `../../themes/guides/comic-guide.css` a `themes/guides/comic-guide.css`. Las plantillas ya traen el sprite de `components/mascot-sprite.html` pegado una vez después de `<body>`; como máximo un personaje por panel, en los momentos clave. Fuentes del sistema, sin `assets/fonts/`.

Plantillas Metro (`01`–`06`): después de aprobar el esquema, elegí un ejemplo editable de `examples/guide-templates/` según la tarea:

- `01-comparacion.html`: contrastar conceptos con los mismos criterios y un caso común.
- `02-problema.html`: enseñar un procedimiento con pasos, comprobación y práctica.
- `03-recuperacion.html`: practicar sin apuntes con preguntas y respuestas en hojas separadas.
- `04-guion-solo.html`: ensayar una exposición individual con tiempos acumulados, señales y recorte (exposiciones, no clases).
- `05-guion-grupal.html`: coordinar turnos, cambios de diapositiva, frases de pase y contingencias (exposiciones, no clases).
- `06-hoja-clase.html`: dar una clase o tutoría con una fila por diapositiva: diapo · tiempo · qué se hace · respuesta o control · trampa.

En toda guía de clase o exposición (`06`–`08`): señales, no discurso. Nunca escribas un guion literal de «qué decir» salvo que el usuario lo pida explícitamente. En cada fila van primero las respuestas y controles, con los valores exactos; la trampa solo cuando importa. Cada dato aparece una sola vez. No repitas lo que muestra la diapositiva ni lo que ya dicen las notas. La hoja de clase `06` ocupa como máximo 1 página por sesión de ~2 h (2 si hace falta un solucionario). Cuando el usuario pide algo «corto», usá `06`; nunca recortes una plantilla más larga.

Para una plantilla Metro, copiá el HTML elegido y `plantillas.css` a la carpeta de entrega. Copiá también `themes/metro.css` y `assets/fonts/` según `references/flow.md`, y cambiá `../../themes/metro.css` por `themes/metro.css` en el HTML copiado. Reemplazá el contenido de ejemplo por el material del curso; conservá las etiquetas de categoría, revisá los tiempos y ajustá la numeración. Abrí el HTML localmente o imprimí en A4 vertical, escala 100 %, sin encabezados ni pies del navegador. Verificá con `tools/render.sh` y `python3 tools/check_deck.py ... --mode guide --expect N --dom`: los ejemplos tienen una página, salvo recuperación, que tiene dos. `--dom` solo mira el borde de la página: revisá en el PNG que nada quede debajo del pie. Estas plantillas no cambian `tools/speaker_guide.py`.

## Cinco temas A4 experimentales (no Metro)

Después de aprobar el esquema, copiá el HTML elegido de `examples/temas-a4/` a la carpeta de entrega. Los ejemplos son autocontenidos salvo Terminal, que usa su propia hoja de estilos. No agregues `metro.css`, `deck-base.css` ni recursos externos. Los cinco parten de actividades sobre el microclima del patio:

| Tema | Archivo | Cuándo elegirlo |
|---|---|---|
| `editorial-a4` | `01-editorial.html` | Explicar un hallazgo con entradilla, columnas y figura de datos. |
| `plano-lavanda-a4` | `02-plano-lavanda.html` | Enseñar un montaje con dibujo acotado y controles de verificación. |
| `cuaderno-a4` | `03-cuaderno.html` | Registrar observaciones a mano con croquis, margen Cornell y síntesis. |
| `terminal-a4` | `04-terminal.html` | Ensayar una voz con texto grande y señales; cabecera oscura en pantalla y salida monocromática en papel. |
| `bauhaus-a4` | `05-bauhaus.html` | Ensayar varias voces con una partitura de entradas, pases y silencios. |

Para Terminal, copiá también `themes/guides/terminal-guide.css` a `themes/guides/` dentro de la entrega. Si el HTML queda en la raíz de la entrega, cambiá su `href` de `../../themes/guides/terminal-guide.css` a `themes/guides/terminal-guide.css`. Conservá `body.terminal-guide` y las clases `tg-*`: el HTML abre sin conexión con esa ruta relativa y fuentes del sistema.

Sustituí el contenido por el del curso. Actualizá valores, escalas y pies en las figuras; cotas y unidades en el plano; campos del cuaderno; y tiempos, señales y contingencias en los guiones. Conservá una lectura clara sin depender del color. Renderizá con `tools/render.sh` y comprobá con `python3 tools/check_deck.py HTML --mode guide --expect 1 --dom` y `pdfinfo` (los cinco ejemplos ocupan una página A4 vertical). En la impresión manual usá A4 vertical, escala 100 %, fondos activados y encabezados/pies del navegador desactivados. Volvé a verificar si cambia la extensión del material.

## Output Contract

Return the mode, theme (and whether it is experimental), destination path, outline status and plan, checker stdout, for a deck the signature (`pingo` or none) and the profile or request that decided it, HTML path (animated) and PDF path (a deck always has both), speaker guide path if built, and whether gate 2 is still open. Do not claim the deck is approved.

## References

- `references/flow.md` — intake, assembly, gates.
- `references/writing.md` — narrative, editing, density, tone, `TIP`.
- `references/visual-direction.md` — composition, movement and visual critique.
- `references/data-visualization.md` — chart selection and honest comparisons.
- `references/fonts.md` — local font files.
- `references/characters.md` — the original character cast and when to use it.
- `DESIGN.md` — themes, token contract, components, tools.
- `catalog/` — every shared deck component in every deck theme (`live-demo` stays deportivo-only) (`tools/build_catalog.py` regenerates it).
- `tools/` — `check_deck.py`, `outline.py`, `icons.py` (Lucide search + sprite), `speaker_guide.py`, `build_catalog.py`, `render.sh`.
- `references/profiles/` — your own course or author profiles (optional; the folder may not exist). `references/profile-example.md` shows the format.

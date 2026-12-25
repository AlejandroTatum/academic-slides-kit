# Writing

`deck`: one idea per content slide. The spoken sentence is the `.notes` text, not a paragraph on the slide. No source dump.

## Make the point visible and traceable

- Strengthen the title-as-point rule: replace a topic label with a specific claim or takeaway supported by the provided material. Qualify it where the source does; do not invent facts, measurements or certainty. Keep the title concise, but do not sacrifice meaning to meet a word target.
- Give the audience a concrete reason to believe or understand the point: a sourced observation, comparison, worked example, excerpt or labeled diagram, as appropriate. Connect it to the title in the visible content and explain the inference in `.notes`. Keep a trace to the actual file and page/section or other locator in the outline or notes; cite visibly when required. An illustrative example must be labeled as such and cannot become evidence for an unsupported claim.
- If the available sources cannot support the point, narrow it, explicitly mark the evidence as unavailable, or ask for a source; do not fabricate it. Follow profile-specific source rules.
- Choose the visual for its job: show a sequence, contrast, relationship, evidence, or a concrete case. Pick an available component that fits that job and the amount of content; do not repeat icons or cards just to decorate. A visual should add information or make a relationship easier to see, not merely restate the title.
- Covers identify the subject; section pauses orient the audience; conclusions synthesize supported takeaways. They can be intentionally sparse and need not mimic the evidence structure of a content slide.

**Edit test:** Could the title close an unrelated talk unchanged? Replace «Para llevarse» with the question the close answers, such as «¿Quién recibe la CPU?». Hide each diagram caption or arrow label in turn. If no condition, distinction or consequence disappears, cut the repetition or supply the missing cue.

### Example: from topic to point

The repository's `skills/academic-slides-flow/components/flow-steps.html`, markup for `#ciclo`, illustrates the sequence Nuevo → Listo → Ejecución → Terminado, with a return to the tail of the ready queue if the quantum expires while the process is still running and unfinished, and describes waiting for CPU. It is a component example, not a substitute for the course's unit slides. After checking those slides, a content outline could use:

```text
flow-steps | Un proceso listo espera turno de CPU | Secuencia: creación → espera → ejecución | Ejemplo ilustrativo: tras crearse, espera CPU antes de ejecutarse. Fuente: components/flow-steps.html, #ciclo; contrastar con diapositivas de la unidad.
```

Here the sequence explains the wait instead of placing three unrelated icons below “Ciclo de un proceso”. The source locator is relative to `skills/academic-slides-flow/`; replace it with the actual course source and locator when using course evidence. Do not present this illustration as a measured result.

## Cut filler, keep the conditions

Read the title and lead aloud. Delete throat-clearing, replace abstract nouns with the action, and cut a lead that only echoes the title. Keep technical terms, scope, negation, units and uncertainty visible wherever dropping them would change the claim. Compare the edit with the source, not just the word count.

| Antes (illustrative) | Después |
|---|---|
| Es importante destacar que la búsqueda binaria requiere que los datos estén ordenados. | La búsqueda binaria requiere datos ordenados. |
| En este ensayo se observó una reducción de la latencia mediana de 80 a 60 ms con la caché activa. | En este ensayo, con la caché activa, la latencia mediana bajó de 80 a 60 ms. |
| Cabe señalar que una correlación no implica necesariamente una relación de causalidad. | La correlación por sí sola no demuestra causalidad. |

## Read the titles as a story

Before gate 1, hide the visuals and notes. Read the titles in order: what question starts the talk, what does each result explain, and how does the conclusion answer the question? For example: «¿Un proceso listo ya usa la CPU?» → «Un proceso listo espera turno de CPU» → «El proceso usa la CPU al entrar en ejecución». If two titles say the same thing, merge them or name the distinct findings. If a conclusion needs an unstated premise, restore the missing evidence or narrow the conclusion. Let section pauses orient rather than argue.

## Plan variety across the deck

Choose the explanatory structure before the component. Do not reuse the last deck's favorite diagram by default, or turn every kind of content into the same row of cards. Use the catalog to compare alternatives that suit the actual material:

| Content job | Candidate components to inspect |
|---|---|
| Contrast alternatives or trade-offs | `deck-compare` |
| Explain a sequence or process | `flow-steps`, `pipeline-flow`, `stair-steps` |
| Locate events in time | `rail-timeline` |
| Connect a concrete case to a concept | `deck-case-map` |
| Show an artifact or source evidence | `evidence-frame`, `figure-full`, `sheet-frame` |
| Explain implementation | `deck-annotated-code`, `demo-script` |
| Emphasize a supported magnitude | `big-number`, `stat-hero` |

These are candidates, not interchangeable presets: inspect their examples and use only a structure the source material supports. The same family can still look repetitive; swapping `flow-steps` for `pipeline-flow` does not help when the content never needed a sequence. Changing colors, icons, orientation or labels alone does not establish meaningful variety.

Before gate 1, review the full outline's component sequence. Summarize the mix, identify consecutive repetitions or a dominant structure, and replace accidental repetition with a better-fitting component. Explain intentional repetitions in the existing outline notes, without adding fields. Reusing a structure is useful for direct comparisons, a recurring exercise or continuity within one process; do not force a quota of different components or change the meaning just to vary the layout. Keep one theme and stable typography, tokens and navigation.

Before gate 2, inspect the rendered thumbnails as a sequence as well as individually. Check that different information jobs are visibly distinct and that the body of the deck is not one repeated diagram with different text. Covers and section dividers alone do not make repetitive content slides diverse. If a needed structure is missing, follow the existing component-harvest rule rather than inventing one-off CSS. Variety is a planning and visual-review requirement, not something a passing structural checker proves.

## Review composition, not occupancy

Inspect rendered slides individually and as a sequence. Ask what should be seen first, whether the evidence and visual are legible and connected to the point, and whether the composition suits the slide's role. Whitespace can separate ideas, focus attention or give a cover or pause room to breathe. It is suspect when content appears stranded, hierarchy is unclear, a visual is too small to explain anything, or a content slide lacks the support needed to understand its point.

When space feels accidental, first check whether the message or evidence is missing; then use a better-fitting existing component, adjust the distribution within its intended design, split or combine material where appropriate. Preserve legibility and the no ad-hoc CSS rule. Do not add decorative filler, repeat content, or impose a minimum word count or canvas occupancy. A checker pass cannot judge this visual purpose.

## Deck density (default, not a limit)

By default a deck slide shows at most **3 items** and **30 words**. Visual first, with words that guide the speaker:

- One optional `.lead` line under the point-bearing title (≤ 12 words) gives the context.
- Each icon or step has a 1–3 word label and an optional `.desc` line (≤ 6 words): the cue for what to say, not the speech.
- Recap lines are one short sentence each.
- The speaker cues stay in `.notes`: the point, the answer or value to check, the trap. Not a verbatim script unless the user asks for one. Bare labels with no guide are too thin; paragraphs are too much.

- An item is an `<li>` or an element with class `item`. Words are the visible text outside `.notes`, `.kicker`, `.foot`, `pre`, `code`, `svg`, and math.
- When the user asks for more, or the content needs it (a comparison table, a dense recap), mark that slide `data-dense`. Say why in the outline line. The checker still reports its counts and fails it above 60 words: split the slide or move detail to `.notes`.
- When the user wants a denser deck overall, run the checker with `--max-items N` and/or `--max-words N`. Record the values in the outline header.
- Never shrink text to fit the default. Split the slide, move text to `.notes`, or mark it dense.

`guide`: dense, but each card is definition + analogy + trap. The analogy is one concrete image. The trap is the confusion a classmate actually makes.

Color is a category the reader can name. In `metro`, `--a` `--b` `--c` `--d` are four lines. Do not use a line color on a term from another line. In `deportivo`, yellow is the accent on coal or blue; it is not a fifth meaning.

`TIP` marks a term or aside that was not in the user's source list. Put `TIP` in the kicker or beside the term. Do not smuggle extra examinable definitions.

Correct a wrong source definition before it becomes a card. Tell the user what changed and why, in the outline, not only inside the card.

Body text is `p`, `h1`–`h3`, `.title`, `.what`, `.lead`: ≥ 10.5 pt on a guide, ≥ 28 px on a deck. Kicker, footer, mono labels, and terminal chrome may be smaller. Do not shrink body text to fit; cut the sentence or add a page. A class sheet does not grow by pages: one row per slide, so cut the row. A teaching guide (`07`, one panel per class topic) and an explaining guide (`08`, one panel per slide) are cues too: the idea in one sentence, steps or 2–3 keywords, the question with its answer; no paragraph to read aloud, each fact once. Over budget (~2 pages per 2 h class, 1 page per ~10 min talk), cut words, not font size.

Write in the language the course profile or the course repo asks for. Keep commands and identifiers in their real spelling.

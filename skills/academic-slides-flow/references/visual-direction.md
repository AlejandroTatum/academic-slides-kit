# Visual direction for decks

## Compare three compositions at gate 1

Pick one representative **content slide**, not the cover. Hold the chosen theme, real title, evidence, labels and qualifications fixed. Show three small, labeled sketches side by side with the outline. Use the catalog to find components that fit; preview the course material, not the catalog's sample copy. Change what the eye follows, not just color, icons or alignment.

For example, using the illustrative process in `writing.md`, keep «Un proceso listo espera turno de CPU» and the same three states in view:

| A · Sequence | B · Contrast | C · Annotated close-up |
|---|---|---|
| Nuevo → **Listo** (espera CPU) → Ejecución (usa CPU) | Tras Nuevo: **Listo** (espera CPU) frente a Ejecución (usa CPU) | **Listo**: espera CPU. Al margen: viene de Nuevo; pasa a Ejecución (usa CPU). |
| Trace the transition. | Distinguish two easily confused states. | Locate one state in its context. |

Recommend one direction and explain the trade-off: «Elijo B porque la duda es si un proceso listo ya usa la CPU. A aclara el orden y C centra la atención en la espera». Apply the direction to similar material, not every slide. Include it with the component mix in the existing outline review; no separate approval or new outline fields.

## Show the mechanism, not its vocabulary

Try covering the title. Can a student point to the evidence that answers the question? If the only way to answer is to read three labels in order, redraw the example around what changes.

- «¿Qué evita un acierto de caché?» Follow a single request. Show the point where the routes diverge and which read is skipped. Keep the devices in place across the comparison.
- «¿Por qué TCP vuelve a enviar esos bytes?» Match the sequence numbers on the lost and repeated segments. Mark the waiting interval on the sender's side; the sender observes a missing acknowledgment, not the loss itself.
- «¿Qué mitad puedo descartar?» Keep the values in order. Let the audience predict the next interval from the comparison before highlighting it. When zooming into a smaller range, connect its edges to the next row and report the position in the original list.

Use the same test for other subjects: a circuit needs a current path, a derivation needs the changed term, a geographical comparison needs a common map scale. Use cards for independent items, not to stand in for those relationships.

## Follow one case through a talk

Open `catalog/deportivo.html#33` and advance through #39. These are consecutive examples, not seven required layouts. Choose one audience question and follow the same subject across the visuals. Keep the time origin, units and identities stable even when the composition changes.

| Slide | Component | Teaching move |
|---|---|---|
| 33 | `editorial-cover` | Ask when C gets its first turn. Introduce the machine, not the answer. |
| 34 | `illustrated-timeline` | Establish the baseline. Follow C until it first runs. |
| 35 | `ready-queue` | Pause at 2 ms: where does unfinished A go? |
| 36 | `schedule-compare` | Align both schedules. Point to C's first turn on each. |
| 37 | `chart-dumbbell` | Switch explicitly from first response to **total** waiting. Who waits longer? |
| 38 | `math-transform` | Build the mean from the same three measurements. Keep units through rounding. |
| 39 | `visual-close` | Return to C and answer the opening question without promising a universal speedup. |

This example assumes one CPU, arrivals at 0 in A, B, C order, bursts of 6, 2 and 2 ms, no switching overhead and a 2 ms round-robin quantum. The schedules both finish at 10 ms. C starts at 8 vs 4 ms. A starts immediately in both but waits 4 ms after its first turn under round robin. Total waiting equals completion minus arrival minus CPU time here. If you change the example, recompute the whole sequence before editing the graphics.

## Choose motion by what it explains

- **Order or dependency matters:** reveal each step when the speaker names it. Keep the previous step visible if the audience needs it to infer the next. In A, pause on Listo before showing Ejecución.
- **Simultaneous inspection matters:** keep the evidence together. In B, show both states at once; alternating them makes the audience remember the first to compare it with the second.
- Let motion end. After its entrance a slide stays still while the speaker talks; only Pingo keeps a slow breath and a blink. No endless arrows, pulses or spins.
- Keep the theme's animated HTML. If you cannot name what a reveal teaches, leave that content static. Never rely on timing, hover or motion alone to convey a relationship. Use labels, numbering or arrows so the final PDF and reduced-motion view tell the same story. Keep quiz keys in `.notes`.

## Critique before gate 2

Inspect each slide in live HTML and PDF at ≥ 640 px wide, then review the sequence. Name the problem and the change, not just a taste preference:

- **First glance:** what draws attention first? If chrome or an accent outranks the finding, remove the competing emphasis.
- **Evidence:** can you point from the claim to its support without guessing which label belongs where? Bring labels close to their marks. If a long side title squeezes the evidence, try `top` rather than smaller text.
- **Space and rhythm:** does a gap separate ideas or strand a tiny figure? Check the component and distribution before adding anything. Across slides, keep comparisons stable and change structure when the explanatory job changes.
- **Playback:** rehearse each reveal. Check that attention moves to the intended detail, then compare the final state with print and reduced motion. Repair missing context in the static composition before adjusting timing.

# Characters: the deck cast

An original cast of four flat characters that **signal** inside a deck: they point
at the key element, warn about a trap, ask the question, close the recap. Files:
`components/mascot-sprite.html` (the drawings, inline SVG symbols) and
`components/mascot.html` (placements, speech bubble, motion, demo slide).

## Pingo as an opt-in signature

A deck is unsigned by default. When the user or a profile asks for the signature, set `data-signature="pingo"` on `<html>`: a small scarfed portrait then marks every deck slide in screen and print, even on a dense chart. It needs no speech bubble or narration. The shell always links `assets/anim/pingo.js`, which adds nothing without the attribute; do not paste the portrait into each component. The portrait keeps the swept tuft, cream face, orange beak and striped scarf across themes. If Pingo already appears at full size, that pose **is** the signature and replaces the portrait. A different helper does not replace it.

For an expressive appearance, use `ask` to open a question, `think` while the class predicts an answer, `point` beside the evidence, `warn` for a specific trap and `cheer` when a result resolves the question. Let the pose do the work: avoid repeating the headline in a bubble. Check the corners against chart labels, footers and page numbers in both outputs.

## Cast

| Character | Who | Poses (symbol `m-<char>-<pose>`) | Use it for |
|---|---|---|---|
| **Pingo** | Penguin with a scarf, the main guide: curious, upbeat | `point` `think` `warn` (holds a «¡Ojo!» sign) `cheer` `ask` | pointing at the key element, traps, question hooks, milestones |
| **Salchi** | Dachshund; his length is the talk progress (he gets longer each section) | `stretch` (lengthens with `--len`) `sit` `sniff` (nose to the ground, looking for the bug) | section progress, debugging and "find the error" slides |
| **Capi** | Capybara with an orange on its head: barrel body, short legs, big blunt snout with nostrils, small round ears, sleepy eyes; calm, never in a hurry | `calm` (eyes half closed) `ask` `recap` (holds a checklist) | pauses, think-time questions, recap and closing |
| **Lechu** | Tawny owl with round glasses and a bow tie: precise, a little nerdy | `define` (reads a book) `point` `wow` | definitions, "dato" and surprising facts |

## Why characters, and why this style

- An on-screen agent that guides the learner raises motivation and perceived help
  (the *persona effect*: Lester et al., 1997; meta-analysis Schroeder & Adesope, 2014).
- Its value comes from **signaling**: an agent that points at the relevant element
  improves learning (Li, Wang, Mayer & Liu, 2019).
- More realistic agents draw more looks but lower learning (Li, Wang & Mayer, 2024).
- So the cast is a simple flat cartoon: few shapes, strong silhouette, big
  expressive eyes. Reserve full-size poses for teaching; in a signed deck the compact portrait carries identity.

## Rules

1. **Original cast only.** Do not copy or imitate existing characters (Snoopy,
   Peanuts, Tux or any other); if a request names one, serve it with this cast.
2. **One full-size character at most.** Prefer Pingo on covers, pauses, quizzes, recaps and key reveals.
3. **Signal, don't decorate.** Each full-size appearance has a role (table above): point at the
   key element, mark the trap, ask, define, close. Without a role, leave the character out (a signed deck keeps its portrait).
4. **One look per deck.** Keep the same size class (`s`, `m` or `l`) and the theme
   colors across the deck; one main guide (usually Pingo) plus at most one helper.
5. The bubble (`.mascot-say`) is short: up to ~6 words. The slide text still carries the content.
6. Flat rule: no gradients or glows; shading is hard-edged flat tones. Salchi takes
   its colors from the theme tokens; Pingo, Capi and Lechu keep their natural palettes (below).

## How to include a full-size pose

1. Paste the sprite once, right after `<body>` (next to the icon sprite): the whole
   `<svg aria-hidden="true">` block of `components/mascot-sprite.html`. External sprite
   files do not load from `file://`, so it stays inline.
2. Copy the `<style>` block of `components/mascot.html` into the deck.
3. Draw a character where it signals:

```html
<div class="mascot-row">
  <svg class="mascot beside l" viewBox="0 0 200 200" role="img" aria-label="Pingo señala la definición"><use href="#m-pingo-point"/></svg>
  <p class="mascot-say">¡Esto entra en el examen!</p>
  <div class="mascot-target">…the key element…</div>
</div>

<section class="slide has-mascot">
  …kicker, title, content…
  <svg class="mascot in" viewBox="0 0 200 200" role="img" aria-label="Pingo advierte"><use href="#m-pingo-warn"/></svg>
  <p class="mascot-say">Usa IS NULL, no = NULL</p>
  <aside class="notes">…</aside>
</section>

<svg class="mascot wide m" style="--len: 1.5" viewBox="0 0 300 200" preserveAspectRatio="xMinYMax meet"
     role="img" aria-label="Salchi crece con la charla"><use href="#m-salchi-stretch"/></svg>
```

Placements:

- `in` — **the default.** The character stands whole inside the slide, bottom right, and
  `has-mascot` on the `.slide` reserves a right gutter the content never enters (270 px
  character; on `.alt` slides 460 px, vertically centered); the bubble sits above it. Put
  it last, before `.notes`. The size classes do not apply.
- `beside` — in flow next to the element it points at (in a `.mascot-row`; `.rev` puts the
  character on the right).
- `peek-r` (leans in from the right edge, `--m-y`), `peek-b` (rises from the bottom edge,
  `--m-x`) — only where the edge cut clearly reads as intended; a character cut by the
  edge that looks clipped is a defect, use `in`.
- `flip` mirrors a pose (a `point` pose that must point left).
Salchi's gag: raise `--len` by 0.5 at each section opener (1, 1.5, 2, 2.5).

## Pingo's palette

Pingo looks like a real penguin in every theme and on `.alt` slides; his colors are
never derived from `--fg` / `--bg` (that turned him into a pale, inverted penguin on
terminal, pizarra and the plano themes).

| Part | Color |
|---|---|
| back, head, outline of the body | blue-black `#1C2230`, outline `#11141B` |
| flippers, back plane (flat lighter tone) | `#2B3345` |
| face mask, belly | cream `#FBF8F1`, flat belly shade `#E6DED0` |
| beak, feet | orange `#F29A2E`, flat underside `#D9771C` |
| eyes | `#141821` with cream highlights |
| cheeks | pink `#F4A6A8` |
| scarf, tassel, «¡Ojo!» sign, «?» | the theme accent `--m-accent` (default `--a1`) |

The accent is lifted to at least oklch lightness .52 so a dark accent (retro navy)
still reads against the black body; a near-black grey accent (terminal `.alt`) turns
into a light tint. The sign text is dark or light, whichever contrasts with the sign.
To give a terminal deck a colored scarf on `.alt` slides, set
`.slide.alt .mascot { --m-accent: var(--a2); }`.

**Rim.** On dark slides a light rim around Pingo's silhouette keeps the black body
readable. It is automatic: `--m-surface` is the slide color behind him (`--bg`, and
`--alt-bg` on `.slide.alt`), and when its oklch lightness is under .6 the rim is
off-white; on light slides it is transparent. Today that means terminal, pizarra
and the `.alt` slides of deportivo, metro-deck, bauhaus, editorial, retro and the
plano themes. Override per deck or per character with `--m-rim: transparent` or a
color, for example a peeking Pingo over a dark photo.

## Recoloring per theme

Salchi reads only custom properties, so every theme recolors it
with no extra work. Capi, like Pingo, keeps natural colors in every theme (warm brown
fur, dark-brown outline, a light rim on dark slides); `--m-body` recolors his fur and
the «?» and checklist ticks follow `--m-accent`. Lechu does the same (tawny feathers,
cream face and belly, orange beak and feet, pink cheeks, a light rim on dark slides);
`--m-body` recolors his feathers and his bow tie, book cover and sparkles follow `--m-accent`. Set any of these on `.mascot` (or on a parent) to override:

| Property | Paints | Default |
|---|---|---|
| `--m-ink` | outlines, eyes, dark parts | `var(--fg)` |
| `--m-body` | body | a tint of ink on belly |
| `--m-belly` | belly, face, eye shine, paper | `var(--bg)` |
| `--m-accent` | scarf, collar, fruit, «¡Ojo!» sign (also Pingo's) | `var(--a1)` |
| `--m-accent2` | beak, feet, tag, leaf, ribbon | `var(--a2)` |
| `--m-rim` | Pingo's, Capi's and Lechu's light rim | off-white on dark `--m-surface`, else transparent |

On `.slide.alt` the component swaps ink and belly to `--alt-fg` / `--alt-bg`. Dark
themes (terminal, pizarra) therefore draw Salchi as light lines on
the dark surface, like chalk or neon. To give one character its own body color in a
deck, for example a tan Salchi, set `--m-body` on it.

Motion is screen only: entrance, gentle breathing, blink, pointing nudge, and the
bubble pops last. Print (`?print`, the PDF) and reduced motion show the final
static pose.

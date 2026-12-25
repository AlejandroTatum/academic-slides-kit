---
title: 0005 — Densidad por defecto con salida explícita
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/check_deck.py
  - skills/academic-slides-flow/references/writing.md
verified: TBD
status: current
---

# 0005. Densidad por defecto con salida explícita

- **Estado:** aceptado
- **Fecha:** 2026-10-13. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** mazos y control de calidad

## Contexto

Se pidieron diapositivas visuales, con poco texto y hasta tres elementos, pero como valor por defecto y no como límite (`references/writing.md`, sección «Deck density»).

## Decisión

Una diapositiva admite hasta 3 ítems y 30 palabras. `data-dense`, `--max-items` y `--max-words` permiten superarlo a propósito. Desde el 2026-12-24, `data-dense` tiene un tope de 60 palabras.

## Alternativas consideradas

| Opción | Por qué no |
|---|---|
| 20 palabras, el primer valor | Resultó poco para guiar a quien expone; subió a 30 después de un mazo real (`DESIGN.md`) |
| `data-dense` sin tope | Se cambió después de evaluar los mazos entregados; el motivo del número 60 no está registrado |

## Consecuencias

- **A favor:** el exceso de texto se detecta antes de la revisión visual.
- **En contra:** algunos mazos ya entregados no pasan el checker actual.

## Notas

Las reglas vigentes están en [control de calidad](../features/quality-checker/README.md).

---
title: 0011 — Choques con el marco sin excepción para etiquetas
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/check_deck.py
  - skills/academic-slides-flow/tools/test_check_deck.py
verified: TBD
status: current
---

# 0011. Choques con el marco sin excepción para etiquetas

- **Estado:** aceptado
- **Fecha:** 2026-12-24. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** control de calidad

## Contexto

El checker informa texto fuera del marco de su figura. Se intentó permitir las etiquetas apoyadas sobre el borde, pero cada regla ocultaba texto realmente desbordado o rechazaba etiquetas válidas.

## Decisión

No hay excepción para etiquetas sobre el borde: el texto va adentro del marco. Solo los números de `.pin.abs` pueden cruzarlo.

## Alternativas consideradas

| Opción | Por qué no |
|---|---|
| Reglas para reconocer etiquetas válidas | Ocultaban desbordes reales o rechazaban etiquetas correctas, y ningún mazo ni componente del repositorio las usaba |

## Consecuencias

- **A favor:** la regla es simple y predecible.
- **En contra:** un diseño legítimo con la etiqueta sobre el borde también falla.

## Notas

Los límites aceptados del control del pie están en [control de calidad](../features/quality-checker/README.md).

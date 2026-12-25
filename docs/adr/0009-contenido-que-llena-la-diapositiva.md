---
title: 0009 — El contenido se ajusta para llenar la diapositiva
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/assets/fit/fit.js
  - skills/academic-slides-flow/themes/deck-base.css
verified: TBD
status: current
---

# 0009. El contenido se ajusta para llenar la diapositiva

- **Estado:** aceptado
- **Fecha:** 2026-12-11. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** mazos

## Contexto

En mazos reales había diapositivas con mucho espacio vacío, personajes recortados y títulos apretados en la columna lateral (`DESIGN.md`, sección «Fill layout and characters inside»).

## Decisión

`assets/fit/fit.js` agranda o achica el contenido de cada diapositiva hasta el mayor tamaño que entra sin desbordar, tanto en pantalla como en el PDF.

## Alternativas consideradas

No hay alternativas registradas.

## Consecuencias

- **A favor:** los componentes de tamaño fijo ocupan el espacio disponible sin ajustes a mano.
- **En contra:** el tamaño final solo se conoce al abrir el mazo, así que el checker debe medir después del ajuste y la revisión se hace a 640 px o más.

## Notas

El checker mide después del ajuste desde el 2026-12-24. Ver [deck-runtime](../features/deck-runtime/flows.md).

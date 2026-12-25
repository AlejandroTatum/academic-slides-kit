---
title: 0004 — Fuentes, KaTeX e íconos incluidos en el repositorio
owner: academic-slides-kit contributors
sources:
  - scripts/vendor_fonts.sh
  - scripts/vendor_katex.sh
  - scripts/vendor_icons.sh
  - skills/academic-slides-flow/references/fonts.md
verified: TBD
status: current
---

# 0004. Fuentes, KaTeX e íconos incluidos en el repositorio

- **Estado:** aceptado
- **Fecha:** 2026-10-13. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** biblioteca de componentes y todas las entregas

## Contexto

Un mazo tiene que verse igual sin conexión y no depender de un servidor externo (`scripts/vendor_fonts.sh`). Los primeros íconos, dibujados a mano, fueron rechazados por su calidad. Por eso `references/flow.md` prohíbe dibujar íconos a mano.

## Decisión

Las fuentes, KaTeX y los datos de Lucide se guardan en `assets/` y se regeneran con `scripts/vendor_*.sh`. Cada mazo incluye solo los íconos que usa.

## Alternativas consideradas

| Opción | Por qué no |
|---|---|
| Íconos dibujados a mano | Se rechazaron por su calidad |
| Google Fonts | Exige conexión al renderizar |

## Consecuencias

- **A favor:** los mazos funcionan sin conexión.
- **En contra:** el repositorio carga con los archivos, y cada actualización es manual.

## Notas

El checker no garantiza la regla por completo: `check_deck.py:local_sheets` omite sin avisar una hoja de estilos enlazada desde otro servidor, y solo busca por nombre los de Google Fonts.

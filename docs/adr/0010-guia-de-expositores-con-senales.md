---
title: 0010 — La guía de expositores da señales, no un discurso
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/speaker_guide.py
  - skills/academic-slides-flow/references/flow.md
  - skills/academic-slides-flow/examples/guide-templates/08-guia-explicar.html
verified: TBD
status: current
---

# 0010. La guía de expositores da señales, no un discurso

- **Estado:** aceptado
- **Fecha:** 2026-12-24. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** guía de expositores

## Contexto

Los guiones largos no servían: quien exponía no los entendía. Además, el tema Metro ya cansaba en las guías.

## Decisión

La guía es un documento aparte, con un panel por diapositiva y campos cortos con etiqueta, en el tema cómic. Si una nota parece un discurso, `speaker_guide.py` nombra la diapositiva, no escribe nada y termina con código 1.

## Alternativas consideradas

| Opción | Por qué no |
|---|---|
| Guiones literales | No se entendían ni se podían usar al exponer |
| Tema Metro | Se pidió otro para las guías |

## Consecuencias

- **A favor:** la guía se consulta de reojo, con un presupuesto de una página cada 10 minutos.
- **En contra:** las notas de ejemplo escritas en prosa se rechazan hasta que alguien las reemplaza (`speaker_guide.py:read_cues`).

## Notas

Es un documento separado desde el 2026-10-13. La regla de usar señales apareció primero en las plantillas, el 2026-12-11.

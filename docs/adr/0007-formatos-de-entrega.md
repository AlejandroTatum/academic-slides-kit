---
title: 0007 — Formatos de entrega fijos
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/SKILL.md
  - skills/academic-slides-flow/shells/**
  - skills/academic-slides-flow/tools/test_output_formats.py
verified: TBD
status: current
---

# 0007. Formatos de entrega fijos

- **Estado:** aceptado
- **Fecha:** 2026-11-09. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** mazos, guías y guía de expositores

## Contexto

Antes las guías usaban una página apaisada de 297×167 mm, y la animación no estaba garantizada en el HTML entregado. El motivo del cambio no está registrado.

## Decisión

Toda guía es A4 vertical. Todo mazo se entrega como HTML animado y PDF estático, generados desde el mismo archivo con `?print`.

## Alternativas consideradas

| Opción | Por qué no |
|---|---|
| Una copia animada aparte | `SKILL.md` la prohíbe; el motivo no está registrado |

## Consecuencias

- **A favor:** un solo archivo fuente produce las dos versiones, y el PDF muestra siempre el estado final.
- **En contra:** cada animación necesita un estado final legible al imprimir.

## Notas

`tools/test_output_formats.py` comprueba que el formato anterior no vuelva.

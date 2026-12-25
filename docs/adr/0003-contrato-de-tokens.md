---
title: 0003 — Contrato de tokens entre temas y componentes
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/themes/**
  - skills/academic-slides-flow/components/**
  - skills/academic-slides-flow/DESIGN.md
verified: TBD
status: current
---

# 0003. Contrato de tokens entre temas y componentes

- **Estado:** aceptado
- **Fecha:** 2026-10-13. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** temas de mazo y componentes compartidos

## Contexto

La biblioteca pasó a tener varios temas de mazo y componentes compartidos. Hacía falta que cualquier componente funcionara en cualquier tema.

## Decisión

Cada tema de mazo define las mismas variables CSS sobre `themes/deck-base.css`. Los componentes de mazo usan solo esas variables y selectores `:where()`, de especificidad cero, para que un tema pueda reemplazar cualquier estilo.

## Alternativas consideradas

No hay alternativas registradas.

## Consecuencias

- **A favor:** un componente nuevo sirve en los doce temas, y un tema nuevo recibe todos los componentes compartidos.
- **En contra:** cambiar un token o `deck-base.css` afecta a todos los temas, y no debe romper el marcado de mazos anteriores (`tools/test_old_decks.py`).

## Notas

Los componentes adoptaron el contrato ese mismo día. Hoy se cumple en parte: 13 de los 39 componentes del catálogo no usan `:where()` (ver [hallazgos](../features/component-library/README.md#hallazgos)), y varios temas heredan `--tt` o `--ls` de la base en vez de definirlos. La lista de tokens está en [deck-runtime](../features/deck-runtime/README.md).

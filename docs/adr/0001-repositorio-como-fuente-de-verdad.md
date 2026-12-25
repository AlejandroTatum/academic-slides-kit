---
title: 0001 — El repositorio es la fuente de verdad
owner: academic-slides-kit contributors
sources:
  - scripts/sync_skills.sh
  - skills/academic-slides-flow/SKILL.md
verified: TBD
status: current
---

# 0001. El repositorio es la fuente de verdad

- **Estado:** aceptado
- **Fecha:** 2026-10-09. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** la skill completa y los tres directorios de destino

## Contexto

La skill se ejecuta desde copias instaladas en los directorios de cada agente. Una edición hecha en una copia se pierde o queda sin historial, y una skill cuyo propio checker falla no debe llegar a una copia instalada (comentarios de `scripts/sync_skills.sh`).

## Decisión

Editamos solo en este repositorio. `scripts/sync_skills.sh` publica hacia afuera con `rsync --delete`, después de pasar las pruebas y los ejemplos. Nunca se copia en sentido contrario.

## Alternativas consideradas

No hay alternativas registradas.

## Consecuencias

- **A favor:** los destinos son espejos exactos, y un archivo borrado acá deja de cargarse allá.
- **En contra:** cualquier edición directa en un destino se sobrescribe; hay que publicar a mano después de cada cambio.

## Notas

El control creció el 2026-10-13 para incluir el catálogo y la guía de expositores de ejemplo. Ver [publicar y volver atrás](../operations/deploy-and-rollback.md).

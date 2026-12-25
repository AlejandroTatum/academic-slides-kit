---
title: 0012 — Original privado y kit público
owner: academic-slides-kit contributors
sources:
  - scripts/export_public.sh
  - scripts/test_export_public.py
  - public/**
verified: TBD
status: current
---

# 0012. Original privado y kit público

- **Estado:** aceptado
- **Fecha:** 2026-12-25
- **Decide:** quien mantiene el proyecto
- **Afecta:** el repositorio completo, su documentación y su publicación

## Contexto

El repositorio mezclaba la herramienta, útil para cualquiera, con material personal de quien la mantiene. Había que poder publicar la primera sin el segundo.

## Decisión

El repositorio original queda privado, con su historia. Lo público es `academic-slides-kit`: una exportación limpia que empieza con una historia nueva.

`scripts/export_public.sh` escribe el árbol de un commit sin las carpetas privadas. Si encuentra un término privado o un enlace simbólico, se niega y no escribe nada. Antes de publicar, además, alguien revisa la exportación de forma independiente.

## Alternativas consideradas

No hay alternativas registradas.

## Consecuencias

- **A favor:** el kit se puede compartir, y una exportación con un término privado conocido se detiene sola.
- **En contra:** hay que exportar y publicar a mano después de cada cambio, y el control solo encuentra los términos que están en sus listas.
- **En contra:** la historia no se comparte. Por eso `verified:` figura como `TBD` en los documentos del kit.

## Notas

Los perfiles de curso quedan afuera a propósito; `references/profile-example.md` muestra el formato con datos inventados. El portal se dio de baja con esta decisión (ver [0006](0006-portal-con-lista-explicita.md)). Los pasos están en [publicar y volver atrás](../operations/deploy-and-rollback.md).

**2026-12-25, más tarde:** lo que solo tiene el kit vive en `public/`, incluidos sus README y un sitio nuevo; el `README.md` del original ya no se publica (ver [0013](0013-dos-documentos-y-sitio-del-kit.md)).

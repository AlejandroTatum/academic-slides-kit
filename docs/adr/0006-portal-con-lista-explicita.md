---
title: 0006 — Portal con lista explícita de páginas y archivos
owner: academic-slides-kit contributors
sources:
  - public/**
verified: TBD
status: current
---

# 0006. Portal con lista explícita de páginas y archivos

- **Estado:** obsoleto desde el 2026-12-25
- **Fecha:** 2026-11-05. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** portal de documentación

## Contexto

El repositorio contiene perfiles de curso, propuestas y registros internos que no deben terminar publicados por accidente en el sitio.

## Decisión

`_quarto.yml` nombra cada entrada que se renderiza. El workflow revisa `_site` y falla ante cualquier archivo que no esté permitido, en vez de publicarlo.

## Alternativas consideradas

No hay alternativas registradas.

## Consecuencias

- **A favor:** un archivo nuevo del repositorio no se publica solo.
- **En contra:** agregar una página exige actualizar `_quarto.yml` y también la lista del workflow.

## Notas

El control protegía el sitio, no el repositorio.

**2026-12-25:** el portal se dio de baja. La documentación de uso pasó al README cuando el proyecto se separó en un original privado y un kit público (ver [0012](0012-original-privado-y-kit-publico.md)). `_quarto.yml`, las páginas y el workflow dejaron de existir.

**2026-12-25, más tarde:** el kit público volvió a tener un sitio, con esta misma idea de la lista explícita. La decisión vigente es la [0013](0013-dos-documentos-y-sitio-del-kit.md); allí la lista está en un solo lugar.

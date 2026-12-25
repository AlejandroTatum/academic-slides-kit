---
title: 0013 — Dos documentos en el original y un sitio bilingüe en el kit
owner: academic-slides-kit contributors
sources:
  - AGENT_GUIDE.md
  - public/**
  - scripts/export_public.sh
verified: TBD
status: current
---

# 0013. Dos documentos en el original y un sitio bilingüe en el kit

- **Estado:** aceptado
- **Fecha:** 2026-12-25
- **Decide:** quien mantiene el proyecto
- **Afecta:** README, guía para agentes, exportación y sitio público

## Contexto

Un solo README en inglés servía a tres lectores distintos: quien usa el original todos los días, un agente que necesita cada detalle y una persona que llega al kit por primera vez. Al dar de baja el portal ([0006](0006-portal-con-lista-explicita.md)), el kit quedó sin páginas para leer en el navegador.

## Decisión

**En el original**, dos documentos:

- `README.md`, para personas, en español. Es personal y no se publica.
- `AGENT_GUIDE.md`, la referencia completa, en inglés. También va al kit, así que no contiene datos privados. No se llama `AGENTS.md` porque los agentes cargan ese nombre en cada sesión.

**En el kit**, lo que solo él tiene vive en `public/`: `README.md` en español, `README.en.md` en inglés, el sitio de Quarto y su workflow. La exportación copia `public/` sobre la raíz antes de buscar términos privados y se niega si falta `public/README.md`.

**El sitio** cumple estas reglas:

1. Abre en español. El inicio y cada página de uso tienen su versión en inglés, con la misma ruta dentro de `en/`, y cada una enlaza a la otra.
2. Los documentos de `docs/` se publican solo en español. El lado en inglés lo avisa y remite a `AGENT_GUIDE.md`.
3. `_quarto.yml` nombra cada página, sin comodines. El workflow lee esa lista y falla si falta una página, si una página de uso está en un solo idioma o si aparece un archivo inesperado.
4. Una página enlaza solo a otras páginas. Los archivos de afuera se nombran por su ruta.

## Alternativas consideradas

No hay alternativas registradas.

## Consecuencias

- **A favor:** cada lector tiene su documento, y el README privado no puede llegar al kit por olvido.
- **A favor:** una página nueva se agrega a una sola lista; el workflow no tiene una copia.
- **En contra:** cada cambio de uso se escribe dos veces. El control detecta una página faltante, no una traducción desactualizada.
- **En contra:** quien solo lee inglés no tiene los documentos de arquitectura.
- **En contra:** el sitio no se construye en el original: hay que exportar para verlo.

## Notas

Quarto omite los `README.md` cuando la lista usa comodines; por eso también se nombran uno por uno.

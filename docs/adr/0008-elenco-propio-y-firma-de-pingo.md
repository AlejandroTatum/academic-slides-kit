---
title: 0008 — Personajes propios y Pingo como firma
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/references/characters.md
  - skills/academic-slides-flow/assets/anim/pingo.js
  - skills/academic-slides-flow/components/mascot-sprite.html
verified: TBD
status: current
---

# 0008. Personajes propios y Pingo como firma

- **Estado:** aceptado; la firma es optativa desde el 2026-12-25 (ver Notas)
- **Fecha:** 2026-12-10. ADR escrito después, el 2026-12-25, a partir de los registros del repositorio.
- **Decide:** quien mantiene el proyecto
- **Afecta:** todos los mazos

## Contexto

Se pidieron personajes propios para los mazos y, después, que Pingo fuera la marca personal de su autor en todas las diapositivas.

## Decisión

Los mazos usan solo el elenco original. Desde el 2026-12-22, cada diapositiva lleva un retrato de Pingo, salvo que ya haya un Pingo de cuerpo entero.

## Alternativas consideradas

| Opción | Por qué no |
|---|---|
| Snoopy, Peanuts, Tux u otros personajes existentes | No se copian ni se imitan; el motivo no está registrado |

## Consecuencias

- **A favor:** los mazos comparten una identidad reconocible.
- **En contra:** todos los temas y componentes tienen que dejar libre la esquina de la firma.

## Notas

**2026-12-25:** la firma pasó a ser optativa, porque es la marca de una persona y la skill la usan también otras. `assets/anim/pingo.js` firma solo si `<html>` tiene `data-signature="pingo"`; sin ese atributo no agrega nada. Lo pide el usuario o un [perfil](../glossary.md). El shell no trae el atributo y sigue enlazando el script. Pingo queda en el elenco para todos los mazos, y la esquina se sigue dejando libre para los que firman.

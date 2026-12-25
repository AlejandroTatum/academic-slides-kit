---
title: Guía de expositores
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/speaker_guide.py
  - skills/academic-slides-flow/tools/test_speaker_guide.py
  - skills/academic-slides-flow/references/flow.md
verified: TBD
status: current
---

# Guía de expositores

`speaker_guide.py` genera una guía A4 vertical, separada del mazo, con un panel por diapositiva: quién habla, cuánto tiempo y qué señales mirar. Se usa en exposiciones grupales, después del gate 2 (`references/flow.md`, sección "Speaker guide"). Rechaza los textos largos: son señales, no un discurso para leer.

## Componentes

```mermaid
flowchart LR
    deck["Mazo HTML"] --> notes["deck_notes"]
    outline["outline.txt"] --> parse["outline.parse"]
    notes --> cues["read_cues"]
    parse -->|"nota de respaldo"| cues
    parse -->|"tiempos y expositores"| render["render"]
    cues --> render
    render --> height["panel_px"] --> pages["pages"]
    render --> panel["panel"]
    theme["linked_theme o ensure_theme"] --> render
    render --> out["guia-expositores.html"]
```

| Componente | Responsabilidad |
|---|---|
| `Notes`, `deck_notes` | Extraen el texto `.notes` de cada `.slide` |
| `read_cues` | Separa una nota en campos y anota los que se pasan del límite |
| `panel_px`, `pages` | Estiman la altura de cada panel y arman las páginas |
| `panel`, `render` | Generan el HTML, con el reparto en la primera página |
| `linked_theme`, `ensure_theme` | Enlazan o copian la hoja del tema |

Todos están en `tools/speaker_guide.py`, relativo a `skills/academic-slides-flow/`.

## Señales y límites

```text
Idea: una frase. Decir: señal · señal · señal
Pregunta: ¿pregunta probable? → respuesta corta Transición: hacia la siguiente
Fuente: de dónde sale
```

| Etiqueta | Límite | Notas |
|---|---|---|
| `Idea:` | 15 palabras (`MAX_WORDS`) | — |
| `Decir:` | 3 señales (`MAX_CUES`) de 6 palabras cada una (`MAX_CUE_WORDS`) | Se separan con ` · `, con espacios. El texto antes de la primera etiqueta también cuenta como `Decir` |
| `Pregunta:` | 25 palabras, incluida la respuesta | La respuesta va después de `→`. Se puede repetir |
| `Transición:` | 12 palabras | También acepta `Transicion:` |
| `Fuente:` | Sin límite | Nunca se imprime. Llega hasta la etiqueta siguiente o el final |

- Las etiquetas pueden ir en cualquier orden, pero con mayúscula inicial: `idea:` se imprime como texto (`LABEL`; límite aceptado).
- Si la nota del mazo tiene al menos una señal, se usa solo esa nota. Si no tiene ninguna, se usa la del [outline](../outline/README.md). No se mezclan.
- Un campo sin contenido se omite.
- Casi todas las notas de ejemplo de `components/` y del shell son prosa que la herramienta rechaza hasta que el autor las reemplaza.

## Armado de páginas

No se mide en un navegador: la altura se estima con anchos de carácter y altos de línea fijos (`panel_px`).

- `PAGE_PX` = 1065 px es el alto útil de una página A4, sin márgenes ni pie.
- La primera página descuenta el encabezado y el reparto. Las siguientes descuentan 27 px.
- Los paneles se agregan en orden hasta que el siguiente no entra. Un panel nunca se parte.

> Inferred: los 27 px corresponden a la línea "Reparto · desde la diapositiva N" que abre cada página de continuación.

Como es una estimación, después hay que correr el [control de calidad](../quality-checker/README.md) con `--dom` y `--expect N`, donde N es la cantidad de páginas que informa la herramienta.

## Tema

La guía usa siempre `guides/comic-guide.css` (`THEME`):

1. Si el mazo enlaza una hoja local de una carpeta `themes/` y ahí existe `guides/comic-guide.css`, la guía la enlaza con una ruta relativa (`linked_theme`).
2. Si no, la copia a `themes/guides/` junto a la guía e informa `copied:` (`ensure_theme`). Si ya está ahí, la usa sin copiarla.

## Depende de y lo usan

- Usa: `parse`, `clock`, `Plan` y `Slide` de [`outline.py`](../outline/README.md), y `themes/guides/comic-guide.css`.
- Lo usan: el flujo de la skill y `scripts/sync_skills.sh`, que regenera la guía de `examples/deck/` y la compara con la versionada.

## Ver también

[Flujos](flows.md) · [Runtime del mazo](../deck-runtime/README.md) · [Biblioteca de componentes](../component-library/README.md) · [Mensajes y códigos de salida](../../operations/errors.md) · [Glosario](../../glossary.md)

No hay `states.md`: ninguna entidad tiene un ciclo de vida en el código. Tampoco `data.md`: el plan está en los [datos del outline](../outline/data.md) y las señales, en la tabla de arriba.

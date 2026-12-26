---
title: Control de calidad
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/check_deck.py
  - skills/academic-slides-flow/tools/test_check_deck.py
  - skills/academic-slides-flow/SKILL.md
  - skills/academic-slides-flow/references/flow.md
verified: TBD
status: current
---

# Control de calidad

`check_deck.py` aplica controles mecánicos al HTML de uno o más mazos o guías e imprime un hallazgo por línea. No modifica el HTML. `SKILL.md` exige correrlo antes de mostrar el trabajo, y `references/flow.md` pide código 0 antes de mostrar el PDF.

Pasar el control no es una aprobación: el gate 2 sigue siendo una revisión humana.

## Componentes

```mermaid
flowchart LR
    html["HTML"] --> main["main"]
    outline["outline.txt"] --> ocount["outline_count"] --> main
    main -->|"cada HTML"| check["check_file"]
    check --> collected["Collected"]
    collected --> anchors["anchor_lines"]
    collected --> sheets["local_sheets"]
    sheets --> fonts["font_lines"]
    sheets --> sizes["font_findings"]
    check -->|"modo deck"| density["density_lines"]
    check -->|"modo deck"| warn["warning_lines"]
    check -->|"--dom"| dom["dom_overflow"]
    dom --> browser["Navegador headless"]
```

| Componente | Responsabilidad |
|---|---|
| `check_file` | Corre todos los controles sobre un HTML y devuelve sus líneas |
| `Collected` | Junta ids, enlaces, estilos y la cantidad de `.slide` y `.page` |
| `Density` | Cuenta ítems y palabras, y detecta título y componente principal por diapositiva |
| `local_sheets` | Lee los estilos incluidos y las hojas locales enlazadas |
| `dom_overflow` | Mide el diseño en un navegador; ver [flujos](flows.md) |
| `passing` | Decide si una línea cuenta como aprobada; una sola que no lo sea da código 1 |

Todos están en `tools/check_deck.py`, relativo a `skills/academic-slides-flow/`.

## Controles

| Control | Regla | Modo | Límite | ¿Falla? |
|---|---|---|---|---|
| `count` | La cantidad de `.slide` (deck) o `.page` (guide) coincide con `--expect` o con las líneas del outline | Ambos | — | Sí |
| `anchors` | Cada `href="#x"` tiene su `id="x"` | Ambos | — | Sí |
| `fonts` | No aparecen los hosts de Google Fonts, ningún `url(...)` es remoto, y existen las hojas y los archivos locales | Ambos | `REMOTE_HOSTS` | Sí |
| `font-size` | Los tamaños en `px` o `pt` de los selectores de cuerpo llegan al mínimo, y hay al menos uno declarado | Ambos | `MIN_DECK_PX` = 28 px, `MIN_GUIDE_PT` = 10,5 pt | Sí |
| `density` | Diapositiva normal: máximo de ítems y de palabras | deck | `MAX_ITEMS` = 3, `MAX_WORDS` = 30 | Sí |
| `density` | Diapositiva `data-dense`: solo máximo de palabras | deck | `MAX_DENSE_WORDS` = 60, o `--max-words` si es mayor | Sí |
| `warn: density` | Demasiadas diapositivas `data-dense` | deck | `MAX_DENSE_SHARE` = 25 % | No |
| `warn: title` | El título no afirma nada, como "Introducción" o "Tema 3: capa de red" | deck | `GENERIC_TITLES`, `LABEL_TITLE` | No |
| `warn: component` | El mismo componente principal en 3 o más diapositivas, o en 2 seguidas | deck | Fijo en `warning_lines` | No |
| `overflow` | Ningún elemento sale de su página por más de 1 px | Ambos, con `--dom` | Fijo en el script | Sí |
| `collision` | Nada pisa el pie, y ningún texto sale del marco de su figura | deck, con `--dom` | Fijo en el script | Sí |

Detalles que cambian el resultado:

- Con varios HTML, `--mode`, el conteo y los límites valen para todos. Se controlan hasta 4 a la vez (`MAX_PARALLEL`) y los resultados salen en el orden dado, cada grupo después de una línea `== RUTA`. El código es 0 solo si todos pasan.
- Con un solo HTML no hay línea `== RUTA`.
- `--max-items` y `--max-words` reemplazan los límites normales. Solo valen en modo deck.
- Un ítem es un `<li>` o un elemento `.item`. No cuentan las notas, el kicker, el pie, el código ni los SVG (`DENSITY_SKIP_CLASSES`, `DENSITY_SKIP_TAGS`).
- Un número solo en una celda de tabla o matriz no cuenta como palabra (`NUMBER`). Fuera de una celda, sí.
- Las portadas, los separadores y las preguntas de apertura no generan avisos de título ni de componente (`OPENER_CLASSES`).
- Sin `--dom` se imprime `overflow: skipped`, que cuenta como aprobado.

## Qué no controla

- **Composición y calidad visual**, ni otras superposiciones entre elementos. La propia salida lo aclara con `DOM_SCOPE`.
- **Texto sobre un título y notas faltantes.**
- **El contenido del outline**: solo cuenta sus líneas. Lo valida [`outline.py`](../outline/README.md).
- **El PDF**: solo mira el HTML.
- **Tamaños que no están en `px` o `pt`**, ni los de clases consideradas secundarias, como `.kicker` o `.note` (`CHROME_CLASSES`).
- **Hojas de estilo remotas de otros hosts**: `local_sheets` las saltea sin avisar. Solo se detectan los hosts de `REMOTE_HOSTS`.
- **Un `data-mode` ausente o distinto de `--mode`**: mide según `--mode` y no avisa de la diferencia.

Los límites aceptados del control de colisiones están en [flujos](flows.md#límites-aceptados).

## Depende de y lo usan

- Usa: `components/` para reconocer componentes (`component_classes`), ver [biblioteca](../component-library/README.md); un navegador basado en Chromium, solo con `--dom`.
- Mide el diseño que deja el [runtime del mazo](../deck-runtime/README.md) después de ajustar el contenido.
- Lo usan: el flujo de la skill, `scripts/sync_skills.sh` y las pruebas de la [guía de expositores](../speaker-guide/README.md).

## Ver también

[Flujos](flows.md) · [Mensajes y códigos de salida](../../operations/errors.md) · [Glosario](../../glossary.md)

No hay `states.md`: ninguna entidad tiene un ciclo de vida en el código. Tampoco `data.md`: la herramienta no guarda datos.

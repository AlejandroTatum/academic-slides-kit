---
title: Outline — datos
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/outline.py
  - skills/academic-slides-flow/tools/test_outline.py
  - skills/academic-slides-flow/references/flow.md
verified: TBD
status: current
---

# Datos del outline

El modelo vive en memoria mientras corre la herramienta. Lo único que persiste es el archivo de texto.

```mermaid
classDiagram
    class Plan {
        str title
        int duration
        list speakers
        list slides
        list errors
        list notes
        total() int
    }
    class Slide {
        int number
        int line
        str component
        str message
        str visual
        str note
        str speaker
        int seconds
        int start
    }
    Plan "1" *-- "0..*" Slide : slides
```

## Formato del archivo

Una línea por diapositiva o página, en UTF-8. Las líneas vacías se ignoran.

```text
# Planificación de procesos
# duration: 10 min
# speakers: Ana, Luis
cover | Planificación de procesos | portada | Presentamos el tema.
recap | Para llevarse | 3 ideas | Repaso y preguntas. | Luis | 2:00
```

| Campos | Contenido |
|---|---|
| 1 (sin `\|`) | Solo el mensaje. Formato heredado: el componente queda en `-` |
| 4 | componente, mensaje, visual, nota oral |
| 5 | los 4 anteriores y expositor |
| 6 | los 5 anteriores y tiempo |

Cualquier otra cantidad es un error. Los campos 5 y 6 pueden quedar vacíos: para fijar solo el tiempo, dejá vacío el expositor.

### Cabeceras

| Línea | Efecto en `parse` |
|---|---|
| `# duration: …` | Fija `Plan.duration`. Si no se entiende, es un error |
| `# speakers: Ana, Luis` | Fija `Plan.speakers`, separados por comas |
| Primera línea `#` que no es cabecera, antes de cualquier diapositiva | Es el título |
| Las demás líneas `#` | Comentarios |

Poné `# speakers` antes de las diapositivas: `parse` compara cada expositor con la lista leída hasta esa línea. Si la cabecera viene después, un nombre desconocido no se detecta.

### Tiempos

`parse_time` acepta estas formas, sin distinguir mayúsculas:

| Forma | Ejemplo | Segundos |
|---|---|---|
| `m:ss` | `2:30` | 150 |
| Minutos, con o sin `min` o `m` | `10`, `10 min` | 600 |
| Segundos con `s` | `90 s` | 90 |

## Diccionario de datos

| Campo | Tipo | Significado | Valores válidos | Lo escribe |
|---|---|---|---|---|
| `Plan.title` | str | Título del trabajo | Vacío si no hay línea de título | `parse` |
| `Plan.duration` | int o `None` | Duración total, en segundos | `None` sin cabecera | `parse` |
| `Plan.speakers` | list[str] | Expositores, en orden | Vacía sin cabecera | `parse` |
| `Plan.slides` | list[Slide] | Diapositivas, en orden | — | `parse` |
| `Plan.errors` | list[str] | Errores; si hay alguno, no se imprime el plan | — | `parse`, `budget` |
| `Plan.notes` | list[str] | Consejos `note:`, no cambian el código de salida | — | `parse`, `budget` |
| `Plan.total` | int | Suma de `seconds`, calculada | — | propiedad |
| `Slide.number` | int | Posición, desde 1 | — | `parse` |
| `Slide.line` | int | Línea del archivo, desde 1 | — | `parse` |
| `Slide.component` | str | Componente elegido | Nombre de un archivo de `components/`, o `-` en el formato de 1 campo | `parse` |
| `Slide.message` | str | Mensaje de la diapositiva | Más de 8 palabras (`MAX_MESSAGE_WORDS`) genera una nota; no se controla con 1 campo | `parse` |
| `Slide.visual` | str | Descripción de lo visual | Texto libre | `parse` |
| `Slide.note` | str | Nota oral, con [señales](../speaker-guide/README.md) | Texto libre; `outline.py` no la valida | `parse` |
| `Slide.speaker` | str | Quién habla | Un nombre de `Plan.speakers`, si la lista existe | `parse`, `budget` |
| `Slide.seconds` | int o `None` | Duración, en segundos | `None` hasta que `budget` la completa | `parse`, `budget` |
| `Slide.start` | int | Inicio, en segundos desde el comienzo | — | `budget` |

## Reglas de reparto

Todas están en `outline.py:budget`, que solo corre si `parse` no encontró errores.

**Tiempo**

1. Sin `# duration`, cada diapositiva sin tiempo explícito dura 60 segundos.
2. Con `# duration`, si los tiempos explícitos suman más que la duración, es un error y el reparto se detiene.
3. Si suman igual o menos, el resto se divide en partes enteras entre las diapositivas sin tiempo. Los segundos sobrantes van de a uno a las primeras.
4. Si todas tienen tiempo explícito y suman menos que la duración, no hay error ni nota por esa diferencia. El encabezado del plan muestra la duración declarada, no la suma (`render`).
5. Con `# duration`, hay una nota si la cantidad de diapositivas es menor que un tercio de los minutos o mayor que el doble.
6. `start` acumula las duraciones en orden.

**Expositores**

1. Sin `# speakers` no hay reparto: cada diapositiva conserva el expositor de su línea, o ninguno.
2. Con `# speakers` y ninguna línea con expositor, cada persona recibe un bloque contiguo. Los bloques son parejos en cantidad de diapositivas, no en tiempo; si sobran, las primeras personas reciben una más.
3. Si al menos una línea nombra un expositor, las demás heredan el anterior. Las que están antes del primer nombre quedan para la primera persona de la lista.

`test_outline.py:OutlinePlanTests` cubre el reparto parejo, los valores explícitos y el caso sin duración.

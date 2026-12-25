---
title: Guía de expositores — flujos
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/speaker_guide.py
  - skills/academic-slides-flow/tools/test_speaker_guide.py
verified: TBD
status: current
---

# Flujos de la guía de expositores

## Generar la guía

El orden de las validaciones es el de `speaker_guide.py:main`.

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant G as speaker_guide.py
    participant O as outline.parse
    participant D as Carpeta de salida
    U->>G: DECK OUTLINE [--out] [--force]
    opt Argumentos incorrectos o falta un archivo
        G-->>U: usage por stderr, código 2
    end
    G->>O: Leer el outline
    O-->>G: Plan
    opt El plan tiene errores
        G-->>U: Errores del outline, código 1
    end
    G->>G: deck_notes extrae las notas del mazo
    opt Distinta cantidad de diapositivas
        G-->>U: Cantidad en el mazo y en el outline, código 1
    end
    G->>G: read_cues valida cada nota
    opt Alguna nota supera los límites
        G-->>U: Todas las diapositivas por corregir y un ejemplo, código 1
    end
    G->>D: Buscar una guía anterior
    opt Existe y no se pasó --force
        G-->>U: Aviso de que ya existe, código 1
    end
    G->>D: Crear la carpeta si falta
    G->>D: Copiar el tema si el mazo no lo enlaza
    G->>G: render arma los paneles y las páginas
    G->>D: Escribir la guía
    G-->>U: Diapositivas, expositores, páginas y ruta, código 0
```

Cada bloque `opt` termina la ejecución. Los mensajes completos están en el [catálogo de errores](../../operations/errors.md).

## Garantías ante una falla

- **No se escribe nada** si falla alguna de las validaciones del diagrama: todas ocurren antes de crear la carpeta, copiar el tema o escribir la guía. `test_speaker_guide.py` lo comprueba para notas largas, cantidad distinta, errores del outline y guía existente.
- **Se informan todas las notas por corregir** en una sola corrida, no solo la primera (`test_long_cue_text_is_rejected_naming_every_slide`).
- **El mazo y el outline no se modifican** (`test_writes_a_separate_guide_that_passes_the_guide_checker`).
- **No hay reintentos.** Después de corregir se vuelve a correr el comando completo.

La garantía no cubre los errores del sistema de archivos durante la escritura, que la herramienta no captura. Por ejemplo, si `--out` es una carpeta existente y se pasa `--force`, Python corta con `IsADirectoryError` y código 1, y el tema puede quedar copiado.

## Regenerar

Con `--force` la guía anterior se reemplaza completa, incluidos los cambios hechos a mano. El valor por defecto es `guia-expositores.html`, junto al mazo; `--out` lo cambia.

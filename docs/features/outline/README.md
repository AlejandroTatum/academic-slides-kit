---
title: Outline y plan de tiempos
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/outline.py
  - skills/academic-slides-flow/tools/test_outline.py
  - skills/academic-slides-flow/references/flow.md
verified: TBD
status: current
---

# Outline y plan de tiempos

`outline.py` lee el outline, lo valida e imprime el plan: cuándo empieza cada diapositiva, cuánto dura y quién habla. Ese plan se muestra junto con el outline en el gate 1 (`references/flow.md`, sección "Gate 1 — outline"). No modifica el archivo (`test_outline.py:OutlinePlanTests`).

Casos de uso:

- Detectar errores de formato, componentes, tiempos o expositores antes de armar el HTML.
- Repartir la duración y los expositores cuando el autor no los fija.
- Entregar el plan ya calculado a la [guía de expositores](../speaker-guide/README.md).

## Componentes

```mermaid
flowchart LR
    file["outline.txt"] --> parse["parse"]
    comps["components/*.html"] -->|"nombres válidos"| parse
    parse --> ptime["parse_time"]
    parse -->|"solo sin errores"| budget["budget"]
    parse -->|"Plan"| main["main"]
    main --> render["render"]
    render --> out["Plan en stdout"]
    parse -->|"import"| guide["speaker_guide.py"]
    file -->|"cuenta líneas"| count["check_deck.py: outline_count"]
```

| Componente | Responsabilidad | Código |
|---|---|---|
| `parse` | Lee cabeceras y líneas, junta errores y notas, y llama a `budget` si no hubo errores | `tools/outline.py:parse` |
| `parse_time` | Convierte un texto en segundos, o devuelve `None` | `tools/outline.py:parse_time` |
| `budget` | Reparte tiempo y expositores | `tools/outline.py:budget` |
| `render` | Arma las líneas del plan, los totales por expositor y las notas | `tools/outline.py:render` |
| `main` | Valida argumentos y define el código de salida | `tools/outline.py:main` |

Las rutas de `tools/`, `components/` y `references/` son relativas a `skills/academic-slides-flow/`.

## Quién lo usa

Hay dos consumidores, y no leen el archivo de la misma manera:

- **`speaker_guide.py`** importa `parse()`, así que aplica las mismas validaciones y el mismo reparto.
- **`check_deck.py`** no importa este módulo. Su función `outline_count()` solo cuenta las líneas que no están vacías ni empiezan con `#`. Un outline con errores puede pasar ese conteo: hay que correr `outline.py` aparte.

`scripts/sync_skills.sh` también lo ejecuta sobre `examples/deck/outline.txt` antes de sincronizar.

## Depende de

- `components/`: `parse` toma como válidos los nombres de sus archivos `.html`. Ver [biblioteca de componentes](../component-library/README.md).
- Solo la biblioteca estándar de Python.

## Ver también

[Datos](data.md) · [Control de calidad](../quality-checker/README.md) · [Mensajes y códigos de salida](../../operations/errors.md) · [Glosario](../../glossary.md)

No hay `states.md`: ninguna entidad tiene un ciclo de vida en el código. Tampoco `flows.md`: el recorrido es lineal y lo muestra el diagrama de arriba.

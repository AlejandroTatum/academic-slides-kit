---
title: Puesta en marcha local
owner: academic-slides-kit contributors
sources:
  - AGENT_GUIDE.md
  - scripts/**
  - skills/academic-slides-flow/tools/render.sh
verified: TBD
status: current
---

# Puesta en marcha local

## Requisitos

El repositorio no fija versiones de Python ni del navegador. La columna «Comprobado con» indica lo que se usó al verificar este documento.

| Herramienta | Para qué | Comprobado con |
|---|---|---|
| Python 3 y `pytest` | Herramientas y pruebas. `pytest` es la única dependencia de Python obligatoria; `pytest-xdist` es opcional y corre las pruebas en paralelo | 3.14.10 |
| Brave, Chromium o Google Chrome | PDF, `--dom` y varias pruebas | Chromium |
| `pdftoppm` (poppler) | Miniaturas de `render.sh` | instalado |
| `rsync` | `sync_skills.sh` | instalado |

Para regenerar fuentes, KaTeX o íconos hacen falta otras herramientas: ver [biblioteca de componentes](../features/component-library/README.md).

El sitio del kit necesita además [Quarto](https://quarto.org) 1.11.9. En el original no se construye: sus fuentes están en `public/` y toman su lugar al [exportar](deploy-and-rollback.md#exportar-el-kit-público).

## Pasos

Desde la raíz del repositorio:

```bash
python3 -m venv .venv && .venv/bin/pip install pytest pytest-xdist
.venv/bin/python -m pytest -q -n 4 --dist loadfile skills/academic-slides-flow/tools scripts
.venv/bin/python skills/academic-slides-flow/tools/check_deck.py \
  skills/academic-slides-flow/examples/deck/index.html \
  --mode deck --outline skills/academic-slides-flow/examples/deck/outline.txt --dom
```

Si no instalás `pytest-xdist`, sacá `-n 4 --dist loadfile`; `sync_skills.sh` lo detecta solo. No uses `-n` sin `--dist loadfile`: cada proceso repite las capturas del navegador y tarda más que en serie.

Para ver los componentes, abrí `skills/academic-slides-flow/catalog/index.html` en el navegador. Para armar un primer mazo, seguí `AGENT_GUIDE.md`, sección «First deck».

## Cómo saber que funciona

- `pytest` termina sin fallas. Revisá también los `skipped`: sin un navegador, varias pruebas se omiten en vez de fallar.
- `check_deck.py` termina con código 0 e imprime `overflow: pass`.

## Problemas comunes

| Síntoma | Solución |
|---|---|
| `!! .venv not found` al sincronizar | Creá el entorno con el primer comando de arriba |
| `overflow: error FileNotFoundError` | No hay ningún navegador de la lista en el `PATH` |
| `!! catalog/ is stale` | Corré `python3 skills/academic-slides-flow/tools/build_catalog.py` |

El resto de los mensajes está en el [catálogo de errores](errors.md).

---
title: Catálogo de errores
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/check_deck.py
  - skills/academic-slides-flow/tools/outline.py
  - skills/academic-slides-flow/tools/speaker_guide.py
  - skills/academic-slides-flow/tools/icons.py
  - skills/academic-slides-flow/tools/build_catalog.py
  - skills/academic-slides-flow/tools/render.sh
  - scripts/sync_skills.sh
  - scripts/export_public.sh
verified: TBD
status: current
---

# Catálogo de errores

Las herramientas de Python comparten una convención: **0** pasa, **1** hay algo que corregir, **2** el comando está mal escrito. Ninguna reintenta por su cuenta.

## `check_deck.py`

Los resultados salen por stdout. Las líneas `warn:` nunca cambian el código de salida. Las reglas están en [control de calidad](../features/quality-checker/README.md).

| Mensaje | Causa | Qué hacer |
|---|---|---|
| `count: expected N, found M` | El HTML no tiene tantas diapositivas o páginas como el outline o `--expect` | Alinear el HTML y el outline |
| `anchors: missing id for #x` | Un enlace interno no tiene destino | Agregar el `id` o corregir el enlace |
| `fonts: remote …` | Se usa una fuente o una URL remota | Usar los archivos de `assets/fonts/` |
| `fonts: missing …` | Falta una hoja de estilos o un archivo de `url(...)` | Copiar el archivo o corregir la ruta |
| `font-size: … minimum …` | Texto de cuerpo por debajo del mínimo del modo | Agrandar el texto |
| `font-size: missing body size` | Ninguna regla de cuerpo declara un tamaño | Enlazar el tema |
| `density: … (max N)` | Demasiados ítems o palabras | Recortar o usar `data-dense` |
| `overflow: … exceeds page` | Un elemento sale de la página | Achicar o reorganizar |
| `collision: …` | Contenido sobre el pie, o texto fuera del marco de su figura | Reubicarlo |
| `read: error …` | Con varios HTML, no se pudo leer ese archivo; los demás se controlan igual | Corregir la ruta y repetir |
| `overflow: error …` | El navegador falta, falló, tardó más de 30 s o no devolvió el informe | Revisar la instalación y repetir |

Con un solo HTML, si ese archivo no existe no hay un mensaje propio: sale un `FileNotFoundError` de Python con código 1. Lo mismo pasa si no existe el outline.

## `outline.py`

| Mensaje | Causa | Código |
|---|---|---|
| `outline: bad duration …` | `# duration` no se entiende | 1 |
| `outline: line N needs 1 or 4-6 fields, found M` | Cantidad de campos incorrecta | 1 |
| `outline: line N unknown component …` | No existe ese archivo en `components/` | 1 |
| `outline: line N speaker … is not in # speakers` | El nombre no figura en la cabecera | 1 |
| `outline: line N bad time …` | El tiempo no se entiende | 1 |
| `outline: explicit times … exceed duration …` | Los tiempos suman más que la duración | 1 |
| `note: …` | Consejo sobre el largo o la cantidad de diapositivas | 0 |
| `usage: …` | Argumentos incorrectos o archivo inexistente | 2 |

## `speaker_guide.py`

También muestra los errores de `outline.py`. Si falla por alguna de estas causas, no escribe la guía.

| Mensaje | Causa | Código |
|---|---|---|
| `speaker-guide: deck has N slides, outline has M` | El mazo y el outline no coinciden | 1 |
| `speaker-guide: slide N «…»: …` | Una nota es un discurso y no señales | 1 |
| `speaker-guide: … exists (use --force)` | La guía ya existe | 1 |
| `usage: …` | Argumentos incorrectos o archivo inexistente | 2 |

## Otras herramientas

| Herramienta | Mensaje | Causa | Código |
|---|---|---|---|
| `icons.py` | `icons: unknown …` | El ícono no existe; sugiere nombres parecidos si los hay | 1 |
| `icons.py` | `icons: no match for …` | La búsqueda no encontró nada | 1 |
| `build_catalog.py` | `catalog: … has no deck slide` | Un componente de la lista no tiene una diapositiva | 1 |
| `sync_skills.sh` | `!! .venv not found …` | Falta el entorno de Python | 1 |
| `sync_skills.sh` | `!! examples/deck/guia-expositores.html is stale …` | La guía de ejemplo no coincide con lo que genera la herramienta | 1 |
| `sync_skills.sh` | `!! catalog/ is stale …` | Falta regenerar el catálogo | 1 |
| `export_public.sh` | `private data found, nothing was written` | Un archivo o un nombre contiene un término privado; muestra solo la ruta y la línea dentro de la carpeta exportada, donde `public/` ya está en la raíz | 1 |
| `export_public.sh` | `symbolic links found, nothing was written` | El commit contiene enlaces simbólicos | 1 |
| `export_public.sh` | `missing …`, `… has no terms`, `set REPORT_CONTENT_ROOT first`, `… already exists`, `… is not a commit` | Falta una de las dos listas de términos, está vacía, el destino ya existe o lo pedido no es un commit | 2 |
| `export_public.sh` | `… has no public/README.md: the private README.md would be published` | El commit no tiene el README del kit; suele ser anterior a `public/` | 2 |

`render.sh` no define mensajes de error propios: corta en el primer comando que falla (`set -eu`) y muestra el error de ese comando.

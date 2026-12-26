---
title: Despliegue
owner: academic-slides-kit contributors
sources:
  - scripts/sync_skills.sh
  - scripts/export_public.sh
  - public/**
verified: TBD
status: current
---

# Despliegue

Hay dos destinos independientes, la skill instalada y el kit público: publicar uno no actualiza el otro. Los dos se publican a mano. El kit tiene además un sitio, que se publica solo con cada cambio en su rama `main`.

```mermaid
flowchart TB
    repo["Repositorio original<br/>(privado)"]
    gate["Controles previos<br/>pruebas, ejemplos y catálogo"]
    subgraph local["Máquina del usuario"]
        claude["~/.claude/skills"]
        codex["~/.codex/skills"]
        pi["~/.pi/agent/skills"]
    end
    search["Búsqueda de<br/>términos privados"]
    folder["Carpeta exportada"]
    kit["academic-slides-kit<br/>(público)"]
    site["Sitio en<br/>GitHub Pages"]
    repo -->|"sync_skills.sh"| gate
    gate -->|"rsync --delete"| claude
    gate -->|"rsync --delete"| codex
    gate -->|"rsync --delete"| pi
    repo -->|"export_public.sh<br/>public/ reemplaza la raíz"| search
    search -->|"Sin hallazgos"| folder
    folder -->|"Revisión y publicación a mano"| kit
    kit -->|"docs.yml: construye y controla"| site
```

| Destino | Dónde | Quién lo publica | Cuándo |
|---|---|---|---|
| Skill | Los tres directorios de `sync_skills.sh:TARGETS` | Una persona, a mano, con `--apply` | Cuando se decide publicar |
| Kit público | Repositorio `academic-slides-kit` | Una persona, a mano, desde la carpeta exportada | Después de una revisión independiente |
| Sitio | GitHub Pages del kit | El workflow `docs.yml` del kit | Con cada cambio en `main` del kit |

## Skill

`sync_skills.sh` corre los controles antes de copiar, incluso sin `--apply`. Si alguno falla, no llega a la copia. Si todos pasan, anota el árbol comprobado en `.venv/sync-verified` y no los repite mientras no cambien la skill, el script, Python, `pytest` ni el navegador. Un directorio de destino que no existe se omite con un aviso.

La copia usa `--delete`: el destino queda como espejo exacto y se pierde cualquier edición hecha ahí. Los pasos están en [publicar y volver atrás](../operations/deploy-and-rollback.md).

## Kit público

`export_public.sh` escribe en una carpeta nueva el árbol de un commit; los cambios sin commit no entran.

1. Exige las dos listas de términos privados. Si falta una o está vacía, termina con código 2.
2. Quita las carpetas privadas (`PRIVATE_PATHS`).
3. Se niega si queda un enlace simbólico.
4. Copia el contenido de `public/` sobre la raíz y quita `public/`. Así, el `README.md` privado no llega al kit. Si el commit no tiene `public/README.md`, termina con código 2.
5. En el encabezado de los documentos de `docs/`, reemplaza `owner:` y pone `verified: TBD`.
6. Busca los términos en el contenido, incluidos los archivos binarios, y en los nombres. Si encuentra alguno, muestra la ruta y la línea, no escribe nada y termina con código 1.
7. Escribe la carpeta y lista los archivos binarios, para que una persona los mire.

El motivo de esta separación está en el [ADR 0012](../adr/0012-original-privado-y-kit-publico.md).

## Sitio

Las fuentes están en `public/` del original y en la raíz del kit. `docs.yml` construye el sitio con Quarto en cada pull request y lo publica solo desde `main`. Antes de publicar comprueba tres cosas, y falla si alguna no se cumple:

- cada página de uso existe en español y en inglés;
- están todas las páginas de la lista `render` de `_quarto.yml`;
- no hay ningún otro archivo, salvo los recursos permitidos.

Las reglas están en el [ADR 0013](../adr/0013-dos-documentos-y-sitio-del-kit.md).

## Pruebas sin integración continua

El único workflow es el del sitio. Las pruebas de `tools/` y el checker corren a mano o dentro de `sync_skills.sh`: una pull request no muestra si las pruebas pasan.

## Preguntas abiertas

- ¿Deben correr las pruebas de `tools/` en las pull requests? (responsable: quien mantiene el proyecto)

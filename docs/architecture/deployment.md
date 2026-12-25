---
title: Despliegue
owner: academic-slides-kit contributors
sources:
  - scripts/sync_skills.sh
  - scripts/export_public.sh
verified: TBD
status: current
---

# Despliegue

Hay dos destinos independientes: publicar uno no actualiza el otro. Los dos se publican a mano; no hay integración continua ni sitio web.

```mermaid
flowchart LR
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
    repo -->|"sync_skills.sh"| gate
    gate -->|"rsync --delete"| claude
    gate -->|"rsync --delete"| codex
    gate -->|"rsync --delete"| pi
    repo -->|"export_public.sh"| search
    search -->|"Sin hallazgos"| folder
    folder -->|"Revisión y publicación a mano"| kit
```

| Destino | Dónde | Quién lo publica | Cuándo |
|---|---|---|---|
| Skill | Los tres directorios de `sync_skills.sh:TARGETS` | Una persona, a mano, con `--apply` | Cuando se decide publicar |
| Kit público | Repositorio `academic-slides-kit` | Una persona, a mano, desde la carpeta exportada | Después de una revisión independiente |

## Skill

`sync_skills.sh` corre los controles antes de copiar, incluso sin `--apply`. Si alguno falla, no llega a la copia. Un directorio de destino que no existe se omite con un aviso.

La copia usa `--delete`: el destino queda como espejo exacto y se pierde cualquier edición hecha ahí. Los pasos están en [publicar y volver atrás](../operations/deploy-and-rollback.md).

## Kit público

`export_public.sh` escribe en una carpeta nueva el árbol de un commit; los cambios sin commit no entran.

1. Exige las dos listas de términos privados. Si falta una o está vacía, termina con código 2.
2. Quita las carpetas privadas (`PRIVATE_PATHS`).
3. Se niega si queda un enlace simbólico.
4. En el encabezado de los documentos de `docs/`, reemplaza `owner:` y pone `verified: TBD`.
5. Busca los términos en el contenido, incluidos los archivos binarios, y en los nombres. Si encuentra alguno, muestra la ruta y la línea, no escribe nada y termina con código 1.
6. Escribe la carpeta y lista los archivos binarios, para que una persona los mire.

El motivo de esta separación está en el [ADR 0012](../adr/0012-original-privado-y-kit-publico.md).

## Sin integración continua

No hay workflows. Las pruebas de `tools/` y el checker corren a mano o dentro de `sync_skills.sh`: una pull request no muestra si las pruebas pasan.

## Preguntas abiertas

- ¿Deben correr las pruebas de `tools/` en las pull requests? (responsable: quien mantiene el proyecto)

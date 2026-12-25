---
title: Contexto del sistema (C4 nivel 1)
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/SKILL.md
  - skills/academic-slides-flow/tools/render.sh
  - scripts/**
verified: TBD
status: current
---

# Contexto del sistema

`academic-slides-flow` es una skill para agentes de código: les da instrucciones, plantillas y herramientas para armar diapositivas universitarias (modo `deck`) y guías de estudio (modo `guide`). Este repositorio es su fuente de verdad. El uso paso a paso está en `AGENT_GUIDE.md`, en la raíz del repositorio.

```mermaid
flowchart LR
    user(["Usuario<br/>Pide el material y lo aprueba"])
    agent["Agente de código<br/>Claude Code, Codex o Pi"]
    skill["<b>academic-slides-flow</b><br/>Instrucciones, plantillas y herramientas"]
    browser["Navegador Chromium<br/>(externo)"]
    npm["Registro npm<br/>(externo)"]
    kit["academic-slides-kit<br/>(repositorio público y sitio)"]
    user -->|"Pide un mazo o una guía"| agent
    agent -->|"Lee instrucciones y ejecuta tools/"| skill
    skill -->|"Imprime el PDF y mide el DOM"| browser
    skill -->|"Descarga KaTeX y Lucide al actualizarlos"| npm
    skill -->|"Se exporta sin material privado"| kit
```

| Actor o sistema | Rol | Integración | Evidencia |
|---|---|---|---|
| Usuario | Elige modo y tema; aprueba el outline y revisa el PDF | Conversación con el agente | `SKILL.md`, sección Hard Rules |
| Agente de código | Ejecuta la skill desde su copia instalada | Archivos en su directorio de skills | `scripts/sync_skills.sh:TARGETS` |
| Navegador Chromium | Convierte HTML en PDF y mide desbordes | Línea de comandos, sin interfaz | `tools/render.sh`, `tools/check_deck.py:dom_overflow` |
| Registro npm | Origen de KaTeX y Lucide | `npm pack`, solo al actualizar esos recursos | `scripts/vendor_katex.sh`, `scripts/vendor_icons.sh` |
| `academic-slides-kit` | Versión pública, con historia propia y un sitio de documentación | Exportación de un commit, a mano | `scripts/export_public.sh` |

## Contenedores

No hay servidor, base de datos, API ni inicio de sesión, por eso no existe un documento de nivel 2 aparte. El repositorio entrega una sola cosa, la skill: archivos estáticos y scripts de Python y shell que corren en la máquina del usuario. Ver [despliegue](deployment.md).

Cada entrega que arma el agente es una carpeta fuera de este repositorio, con sus propias copias del tema, las fuentes y los scripts (`references/flow.md`, sección Assemble).

## Perfiles de curso

Los perfiles son archivos de cada usuario en `references/profiles/`. Son privados por diseño: la exportación pública los excluye, y la skill funciona sin ellos. `references/profile-example.md` muestra el formato con datos inventados.

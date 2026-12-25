---
title: Biblioteca de componentes
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/components/*.html
  - skills/academic-slides-flow/tools/build_catalog.py
  - skills/academic-slides-flow/tools/test_build_catalog.py
  - skills/academic-slides-flow/tools/icons.py
  - skills/academic-slides-flow/assets/icons/**
  - skills/academic-slides-flow/assets/katex/**
  - skills/academic-slides-flow/assets/fonts/**
  - skills/academic-slides-flow/references/fonts.md
  - skills/academic-slides-flow/SKILL.md
  - skills/academic-slides-flow/DESIGN.md
  - scripts/vendor_fonts.sh
  - scripts/vendor_katex.sh
  - scripts/vendor_icons.sh
verified: TBD
status: current
---

# Biblioteca de componentes

Reúne los fragmentos de HTML y CSS con los que se arma un mazo o una guía, los recursos locales que necesitan (letras, íconos y KaTeX) y un catálogo para elegirlos a la vista antes del gate 1. Las rutas son relativas a `skills/academic-slides-flow/`, salvo `scripts/`, que está en la raíz del repositorio. Los términos están en el [glosario](../../glossary.md).

No hay `data.md` ni `states.md`: el código no define un esquema de datos ni una entidad con ciclo de vida.

## Componentes (C4 nivel 3)

```mermaid
flowchart LR
    subgraph fuentes["Fuentes"]
        comp["components/*.html"]
        themes["themes/*.css"]
        shell["shells/deck.html"]
    end
    subgraph recursos["Recursos incorporados"]
        lucide["assets/icons/lucide"]
        katex["assets/katex"]
        fonts["assets/fonts"]
    end
    build["build_catalog.py"]
    icons["icons.py"]
    catalog["catalog/*.html"]
    vendor["scripts/vendor_*.sh"]
    npm["npm (externo)"]
    system["Fuentes del sistema (externo)"]
    comp --> build
    themes --> build
    shell --> build
    build --> catalog
    catalog -.->|"enlaza"| katex
    themes -->|"url(...)"| fonts
    lucide --> icons
    npm --> vendor
    system --> vendor
    vendor --> lucide
    vendor --> katex
    vendor --> fonts
```

| Componente | Responsabilidad | Código |
|---|---|---|
| Fragmentos | Un archivo por patrón visual | `components/*.html` |
| Generador del catálogo | Arma un mazo por tema con todos los componentes de la lista y un índice | `tools/build_catalog.py:build_deck`, `build_index` |
| Selección de temas | Toma los temas de mazo; descarta `deck-base` y los que imprimen en milímetros | `tools/build_catalog.py:deck_themes` |
| Íconos | Busca por nombre o etiqueta y genera el sprite | `tools/icons.py:search`, `sprite` |
| Actualización de recursos | Descarga o recorta los archivos de terceros | `scripts/vendor_*.sh` |

## Cómo es un archivo de componente

1. **Comentario inicial:** nombre, dónde funciona (`deck, every theme`, `theme: metro`), distribuciones admitidas y reglas de uso.
2. **`<style>`:** se pega una sola vez. Usa los tokens del [contrato](../deck-runtime/README.md). Muchos usan `:where(...)`, que tiene especificidad 0, para que un tema los pueda ajustar.
3. **Markup:** el ejemplo que se repite y se adapta. Los que entran al catálogo traen una `<section class="slide">` completa.
4. **Scripts y enlaces, solo si hacen falta:** `formula-hero` carga KaTeX; `quiz-choice`, `reveal-steps` y `live-demo` traen su propio script.

## Qué entra al catálogo

`components/` tiene 54 archivos. `build_catalog.py:COMPONENTS` lista 39, y con los 12 temas de `deck_themes()` se generan 12 mazos más `index.html`.

`tools/test_build_catalog.py:test_catalog_covers_eligible_component_files` fija la regla: entra todo componente que diga `deck, every theme` en la primera línea y traiga una diapositiva, salvo `icon-sprite`, `live-demo` y `reveal-steps`. Si se agrega uno que la cumple y no se suma a `COMPONENTS`, la prueba falla.

Los 15 que quedan afuera:

| Componentes | Por qué |
|---|---|
| `bar-rows`, `calc-rows`, `stat-cards` | Dicen `deck, every theme`, pero no traen una diapositiva de ejemplo |
| `reveal-steps` | Necesita cambiar el manejo de teclas del shell |
| `live-demo` | Solo para `deportivo` |
| `icon-sprite`, `mascot-sprite` | No son diapositivas; el generador los pega después de `<body>` en cada mazo |
| `nav-footer` | Es el pie de guías y mazos, sin diapositiva propia |
| `concept-card`, `field-bar`, `metro-index`, `quiz-linked`, `terminal-block`, `timeline-steps`, `vs-pair` | Son de la guía `metro` |

## Recursos incorporados

Todo se guarda en el repositorio para que un mazo funcione sin conexión. Los comandos se ejecutan desde la raíz.

| Recurso | Versión | Licencia | Regenerar | Requiere |
|---|---|---|---|---|
| KaTeX | 0.16.22 | MIT | `./scripts/vendor_katex.sh [versión]` | `npm`, `tar`, conexión |
| Lucide (1879 íconos) | 1.56.0 | ISC, y MIT en los íconos derivados de Feather | `./scripts/vendor_icons.sh [versión]` | `npm`, `tar`, `python3`, conexión |
| Letras de los temas nuevos (19 archivos) | No se registra | OFL; AGPL con excepción para PDF en las de URW; Bitstream Vera y Arev en DejaVu. Textos en `assets/fonts/licenses/` | `./scripts/vendor_fonts.sh` | `pyftsubset`, `woff2_compress` y los paquetes de fuentes de Arch que lista el script |
| Barlow, Graduate, Space Grotesk, IBM Plex (14 archivos) | No se registra | OFL. Textos en `assets/fonts/licenses/` | Sin script | — |

- `vendor_katex.sh` y `vendor_icons.sh` borran la carpeta de destino y la rehacen después de descargar el paquete. `vendor_katex.sh` falla si el CSS todavía apunta a archivos `woff` o `ttf`.
- `vendor_fonts.sh` recorta cada letra a los caracteres de `UNICODES`. Un carácter fuera de esa lista se verá con otra letra.
- `references/fonts.md` indica qué tema usa cada letra.

## Depende de / lo usan

- Usa: el shell, los temas y el contrato de tokens del [runtime del mazo](../deck-runtime/README.md).
- Lo usan: el [outline](../outline/README.md), que valida los nombres contra `components/`, y `scripts/sync_skills.sh`, que exige un catálogo al día.

## Hallazgos

- `SKILL.md` («References») y `references/flow.md` dicen que el catálogo tiene todos los componentes compartidos, con `live-demo` como única excepción. No es así: `bar-rows`, `calc-rows`, `reveal-steps` y `stat-cards` también dicen `deck, every theme` y no aparecen. Quien elige a la vista no los ve.
- `DESIGN.md` («Deck themes and the token contract») dice que los componentes de mazo usan selectores `:where(...)`. De los 39 del catálogo, 13 no los usan: `cover`, `question-hook`, `section-divider`, `trace-steps`, `cache-route`, `binary-search`, `editorial-cover`, `illustrated-timeline`, `ready-queue`, `schedule-compare`, `chart-dumbbell`, `math-transform` y `visual-close`. En ellos, un tema necesita más especificidad, o igual y cargarse después, para cambiar un estilo.

## Preguntas abiertas

- ¿Deben entrar al catálogo `bar-rows`, `calc-rows`, `reveal-steps` y `stat-cards`, o hay que corregir `SKILL.md`? (responsable: quien mantiene el proyecto)
- ¿Cómo se regeneran los 14 archivos de fuentes que no tienen script? TBD (responsable: quien mantiene el proyecto)

## Ver también

[Flujos](flows.md) · [Errores](../../operations/errors.md)

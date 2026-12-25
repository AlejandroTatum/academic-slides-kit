---
title: Runtime del mazo
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/shells/*.html
  - skills/academic-slides-flow/themes/**
  - skills/academic-slides-flow/assets/fit/fit.js
  - skills/academic-slides-flow/assets/anim/**
  - skills/academic-slides-flow/tools/render.sh
  - skills/academic-slides-flow/DESIGN.md
  - skills/academic-slides-flow/SKILL.md
verified: TBD
status: current
---

# Runtime del mazo

Es lo que hace funcionar un mazo ya armado: la navegación, el tema, el relleno, la animación, la firma optativa de Pingo y la salida a PDF. Lo usan quien expone (HTML en pantalla) y quien arma el mazo (PDF para revisar). Las rutas son relativas a `skills/academic-slides-flow/`; los términos están en el [glosario](../../glossary.md).

No hay `data.md` ni `states.md`: el código no define un esquema de datos ni una entidad con ciclo de vida.

## Componentes (C4 nivel 3)

```mermaid
flowchart TB
    html["HTML del mazo<br/>copia de shells/deck.html"]
    subgraph css["Estilos, en orden de carga"]
        base["deck-base.css"]
        theme["Un tema de mazo"]
        animcss["anim.css"]
        base --> theme --> animcss
    end
    subgraph js["Scripts, en orden de carga"]
        shell["Script del shell"]
        pingo["pingo.js"]
        fit["fit.js"]
        animjs["anim.js"]
        shell --> pingo --> fit --> animjs
    end
    fonts["assets/fonts/*.woff2"]
    render["tools/render.sh"]
    browser["Navegador Chromium (externo)"]
    poppler["pdftoppm (externo)"]
    html --> css
    html --> js
    theme -->|"url(...)"| fonts
    theme -.->|"--motion"| animjs
    render -->|"abre con ?print"| browser
    browser --> html
    render --> poppler
```

| Componente | Responsabilidad | Código |
|---|---|---|
| Shell de mazo | Navegación por teclado, notas del orador, escala del escenario a la ventana y modo `?print` | `shells/deck.html:show`, `resize`, `PRINT` |
| Shell de guía | Páginas A4 con enlaces internos; enlaza `metro.css` y no carga scripts | `shells/guide.html` |
| Base | Escenario de 1920×1080, contrato de tokens, distribuciones e impresión | `themes/deck-base.css` |
| Tema | Valores de los tokens y decoración | `themes/*.css` |
| Relleno | Agranda o achica el contenido de cada diapositiva para ocupar el espacio libre | `assets/fit/fit.js:fit`, `fits` |
| Animación | Entradas escalonadas, trazos, números que cuentan y barra de progreso | `assets/anim/anim.js`, `assets/anim/anim.css` |
| Firma | Solo si `<html>` tiene `data-signature="pingo"`: agrega el retrato de Pingo a cada diapositiva que no tenga ya uno de cuerpo entero (`#m-pingo-`). Sin el atributo no agrega nada, ni estilos | `assets/anim/pingo.js` |
| Render | Genera el PDF y una miniatura PNG por página | `tools/render.sh` |

Los atajos están en el listener `keydown` de `shells/deck.html`: flechas, `PageUp`/`PageDown`, espacio, `Enter` y `Backspace` navegan; `Home` y `End` van a los extremos; `F` activa la pantalla completa; `N` muestra las notas. El número de diapositiva queda en el hash de la URL.

## Contrato de tokens

Lo define el comentario inicial de `themes/deck-base.css`, que también da un valor por defecto a cada token en `:root`, salvo a `--dot-fg` y `--motion`.

| Token | Significado | Obligatorio |
|---|---|---|
| `--bg`, `--fg`, `--muted` | Fondo, texto y texto secundario | Sí |
| `--a1`, `--a2`, `--a3` | Acentos; cada uno representa una categoría, nunca decoración | Sí |
| `--alt-bg`, `--alt-fg` | Fondo y texto de la diapositiva inversa (`.slide.alt`) | Sí |
| `--display`, `--body`, `--mono` | Familias tipográficas | Sí |
| `--dw`, `--tt`, `--ls` | Peso, mayúsculas y espaciado de los títulos | Sí, según el comentario |
| `--a1-ink`, `--a2-ink`, `--a3-ink` | El acento usado como texto. Por defecto es el mismo acento; el tema lo cambia si no llega a 4.5:1 sobre el fondo | No |
| `--dot-fg` | Color del número sobre un punto relleno. Por defecto, `--bg` | No |
| `--motion` | Carácter de la animación; lo lee `anim.js` | No. Sin un valor conocido queda la animación por defecto |

`tools/test_contrast.py` comprueba el contraste de los `-ink`. Varios temas omiten `--tt` o `--ls` (por ejemplo `pizarra.css`, `retro.css` y `terminal.css`) y heredan el valor de la base.

## Distribuciones

Son clases de `.slide`, definidas en `themes/deck-base.css`.

| Clase | Encabezado | Contenido |
|---|---|---|
| ninguna (`top`) | Arriba, siempre en la misma posición | Centrado en el espacio restante |
| `split` | Columna izquierda (38 %) | Un solo elemento a la derecha |
| `split rev` | Columna derecha (38 %) | Un solo elemento a la izquierda |
| `center` | Centrado | Centrado |
| `alt` | Centrado | Centrado, con colores inversos |

Una diapositiva sin `.kicker` ni `.title` como hijo directo conserva su propia composición.

## Temas de mazo

El estado sale de `SKILL.md` y `DESIGN.md`; un tema experimental pasa a probado cuando un mazo real aprueba el gate 2.

| Tema | Estado | `--motion` |
|---|---|---|
| `deportivo` | Probado | `sweep` |
| `terminal` | Probado | `type` |
| `metro-deck` | Aspecto probado en guías, nuevo en mazos | `line` |
| `pizarra` | Experimental | `chalk` |
| `editorial` | Experimental | `fade` |
| `bauhaus` | Experimental | `shape` |
| `cuaderno` | Experimental | `ink` |
| `pop` | Experimental | `pop` |
| `retro` | Experimental | `window` |
| `plano-lavanda` | Experimental | `plot` |
| `plano-durazno` | Experimental | `plot` |
| `plano-menta` | Experimental | `plot` |

`deportivo.css` es autocontenido: repite la estructura del mazo y traduce sus colores propios (`--blue`, `--gold`) al contrato.

## Temas de guía

Las guías no usan `deck-base.css`, `fit.js` ni la capa de animación.

| Tema | Estado | Dónde vive |
|---|---|---|
| `comic` | Probado | `themes/guides/comic-guide.css` |
| `metro` | Probado | `themes/metro.css` |
| `terminal-a4` | Experimental | `themes/guides/terminal-guide.css` |
| `editorial-a4`, `plano-lavanda-a4`, `cuaderno-a4`, `bauhaus-a4` | Experimental | Dentro de cada HTML de `examples/temas-a4/` |

## Relleno

Para cada diapositiva de contenido, `fit.js:fit` envuelve todo menos el encabezado, las notas, el pie y el personaje en un `.fit`, y busca el mayor `zoom` que cumpla `fits`.

- **Límites:** de 0.6 a 1.6. Primero prueba 1: si entra, busca entre 1 y 1.6; si no, entre 0.6 y 1.
- **Búsqueda:** 9 iteraciones de búsqueda binaria; queda el último valor que entró.
- **Condición (`fits`):** nada sale del margen de la diapositiva, pisa el encabezado, se recorta en su propia caja ni sale del padding del código.
- **Se saltean:** `.alt`, `.figure-full`, las que no tienen `.kicker` ni `.title` como hijo directo y las que no tienen contenido para envolver.
- **Sin garantía en el mínimo:** si nada entra, queda en 0.6 sin avisar, y 0.6 no se prueba. El desborde lo detecta el [control de calidad](../quality-checker/README.md) con `--dom`.

## Depende de / lo usan

- Usa: un navegador Chromium y `pdftoppm` para el PDF; las fuentes locales de la [biblioteca de componentes](../component-library/README.md).
- Lo usan: la [biblioteca de componentes](../component-library/README.md), que arma el catálogo sobre `shells/deck.html`; el [control de calidad](../quality-checker/README.md), que mide la página ya acomodada; y la [guía de expositores](../speaker-guide/README.md), que lee las notas del mazo.

## Hallazgos

- `DESIGN.md` («Overflow checks that proved necessary») dice que el contenido puede exceder su ancho en 8 px. `fit.js:fits` permite 14 px, por las marcas de corte de los temas `plano-*`.
- El comentario de `deck-base.css` dice que todo tema define `--tt` y `--ls`, pero varios los heredan. No tiene efecto visible, porque la base trae valores por defecto.

## Ver también

[Flujos](flows.md) · [Errores](../../operations/errors.md) · [Outline](../outline/README.md)

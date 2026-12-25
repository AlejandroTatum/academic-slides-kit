---
title: Runtime del mazo — flujos
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/shells/deck.html
  - skills/academic-slides-flow/themes/deck-base.css
  - skills/academic-slides-flow/assets/fit/fit.js
  - skills/academic-slides-flow/assets/anim/**
  - skills/academic-slides-flow/tools/render.sh
verified: TBD
status: current
---

# Flujos del runtime

Los componentes están en el [README](README.md).

## Carga en pantalla

```mermaid
sequenceDiagram
    autonumber
    participant B as Navegador
    participant S as Script del shell
    participant P as pingo.js
    participant F as fit.js
    participant A as anim.js
    B->>S: ejecuta el script en línea
    S->>S: resize() y show() según el hash
    B->>P: ejecuta
    opt html con data-signature="pingo"
        P->>P: agrega el retrato donde falta Pingo
    end
    B->>F: ejecuta
    F->>B: registra un listener de load
    B->>A: ejecuta
    A->>A: copia --motion a body[data-motion]
    A->>S: envuelve show()
    A->>A: pinta el progreso y arranca los números
    B-->>F: load y luego fonts.ready
    F->>F: agrega body.fitting y fija los números finales
    F->>F: ajusta cada diapositiva
    F->>F: quita body.fitting
```

- El orden importa: `pingo.js` va antes que `fit.js` para que el retrato lleve la clase `mascot`, que el relleno excluye. `anim.js` va después del shell porque usa `slides`, `current`, `PRINT` y `show`.
- El relleno corre una sola vez, después de `load` y `document.fonts.ready`, para medir con las letras definitivas. Al cambiar el tamaño de la ventana solo se recalcula la escala del escenario (`shells/deck.html:resize`).
- `body.fitting` apaga animaciones y transiciones mientras se mide (`themes/deck-base.css`).
- Con `prefers-reduced-motion` no hay animaciones de `anim.css` ni conteo de números (`anim.js:STILL`).

## PDF con `render.sh`

```mermaid
sequenceDiagram
    autonumber
    actor U as Quien arma el mazo
    participant R as render.sh
    participant B as Navegador sin interfaz
    participant D as HTML del mazo
    participant T as pdftoppm
    U->>R: render.sh index.html [salida.pdf]
    R->>R: busca brave, chromium, google-chrome-stable, google-chrome
    alt hay un navegador
        R->>B: --print-to-pdf con ?print
        B->>D: abre el archivo
        D->>D: el shell agrega body.print
        D->>D: pingo.js firma si hay data-signature="pingo"
        D->>D: anim.js termina sin hacer nada
        D->>D: fit.js ajusta tras load y fonts.ready
        B-->>R: PDF
        R->>T: PDF a 36 dpi
        T-->>R: un PNG por página
        R-->>U: pdf: ruta
    else no hay ninguno
        R->>R: intenta ejecutar brave
        R-->>U: orden no encontrada, código 127
    end
```

- Sin segundo argumento, el PDF queda junto al HTML con el mismo nombre. Las miniaturas usan el prefijo `<salida>-thumb`.
- `body.print` muestra todas las diapositivas, una por página de 1920×1080 (`themes/deck-base.css`). Como `anim.js` corta al ver `PRINT`, ningún elemento queda oculto a mitad de una animación.
- El navegador recibe `--virtual-time-budget=8000`: hasta 8 s de tiempo virtual para cargar y acomodar la página.
- `set -eu` corta en el primer error y no hay reintentos. Sin navegador no se genera el PDF ni las miniaturas. Si lo que falta es `pdftoppm`, el PDF ya quedó escrito, pero el script falla y no imprime la línea `pdf:`.
- `render.sh` también sirve para guías; `?print` no cambia nada ahí, porque `shells/guide.html` no tiene scripts.

Los mensajes y códigos están en [errores](../../operations/errors.md).

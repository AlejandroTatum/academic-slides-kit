---
title: Control de calidad — flujos
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/check_deck.py
  - skills/academic-slides-flow/tools/test_check_deck.py
verified: TBD
status: current
---

# Flujos del control de calidad

## Medición con `--dom`

Los controles estáticos ya corrieron cuando empieza este flujo (`check_deck.py:check_file`). La medición está en `check_deck.py:dom_overflow`. Con varios HTML, este flujo corre una vez por archivo, hasta 4 a la vez, cada uno con su carpeta temporal y su navegador.

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant C as check_deck.py
    participant T as Carpeta temporal
    participant B as Navegador headless
    participant S as Script inyectado
    U->>C: HTML, modo, conteo y --dom
    C->>C: Lee el HTML, agrega la etiqueta base y el script
    C->>T: Escribe check.html
    C->>C: Busca brave, chromium, google-chrome-stable, google-chrome
    C->>B: Abre la copia con --dump-dom, 4000 ms virtuales
    alt No se puede ejecutar o pasan 30 s
        B--xC: OSError o TimeoutExpired
        C-->>U: overflow: error y el tipo de excepción, código 1
    else El navegador responde
        B->>S: Evento load y fuentes listas
        S->>S: Mide desbordes y, en deck, colisiones
        S->>B: Agrega el informe JSON al documento
        B-->>C: DOM final por stdout
        alt Código distinto de 0 y stdout sin check-report
            C-->>U: overflow: error, navegador y código, código 1
        else Falta el informe
            C-->>U: overflow: error no report, código 1
        else Hay hallazgos
            C-->>U: Líneas overflow o collision, código 1
        else Sin hallazgos
            C-->>U: overflow: pass, código 0 si pasó el resto
        end
    end
    C->>T: Se borra al salir del bloque
```

### Qué hace cada paso

- **Copia con `<base>`**: el original no se toca. La etiqueta apunta a la carpeta del HTML para que sigan resolviendo las hojas, fuentes e imágenes relativas.
- **Diseño estable**: los estilos inyectados desactivan animaciones y transiciones. El script espera `load` y `document.fonts.ready`, para medir después de que `fit.js` ajusta el contenido.
- **Desborde**: compara cada elemento con su `.slide` en modo deck o con su `.page` en modo guide. Decide `--mode`, aunque el HTML no declare `data-mode` o declare otro. Tolera 1 px.
- **Colisiones**: solo en deck. Antes de medir muestra los pasos ocultos (`[data-step]`).
- **Navegador**: usa el primero instalado en ese orden. Si no hay ninguno, intenta `brave` y termina en `overflow: error FileNotFoundError`.
- **Tiempo**: los 4000 ms son tiempo virtual del navegador (`--virtual-time-budget`). Los 30 s son el límite real del proceso.

### Fallas

Todas las fallas de este flujo terminan en código 1, y no hay reintentos. Un error de uso termina antes, con código 2. Si el HTML no existe, Python corta con `FileNotFoundError` y código 1, sin imprimir hallazgos. Con varios HTML, el que no se puede leer se informa como `read: error` y el tipo de excepción, y los demás se controlan igual. El detalle está en el [catálogo de errores](../../operations/errors.md).

Un código distinto de 0 del navegador no alcanza para fallar: si stdout contiene `check-report`, la herramienta sigue y busca el informe.

## Límites aceptados

- Las fracciones y unidades, como `1/2` o `10 ms`, cuentan como palabras.
- Una caja de color sin texto sobre el pie no se informa, sea HTML o `foreignObject`.
- La línea `overflow: scope` describe solo el desborde de página, aunque en deck también se miden colisiones.
- Una etiqueta sobre el borde de una figura falla siempre; se quitó la excepción porque ocultaba errores o rechazaba etiquetas válidas ([ADR 0011](../../adr/0011-choques-sin-excepcion-por-etiqueta.md)).
- No se detectan sobre el pie el fondo o borde CSS de un SVG ni las puntas de flecha hechas con `marker`.
- Las formas recortadas con `clip-path` o con relleno `transparent` cuentan como dibujadas.
- Un trazo grueso que apenas roza el pie pasa.
- Solo se probó con Chromium, no con Brave.

Los límites de las notas están en la [guía de expositores](../speaker-guide/README.md).

## Preguntas abiertas

- ¿Conviene probar `--dom` con Brave? Es el primer navegador de la lista y no se probó.

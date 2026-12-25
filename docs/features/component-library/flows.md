---
title: Biblioteca de componentes — flujos
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/tools/build_catalog.py
  - skills/academic-slides-flow/tools/icons.py
  - skills/academic-slides-flow/components/*.html
  - scripts/sync_skills.sh
verified: TBD
status: current
---

# Flujos de la biblioteca

Los componentes están en el [README](README.md); los mensajes y códigos, en [errores](../../operations/errors.md).

## Generar el catálogo y comprobar que está al día

```mermaid
sequenceDiagram
    autonumber
    actor M as Quien mantiene la skill
    participant G as build_catalog.py
    participant C as catalog/
    participant S as sync_skills.sh
    participant X as Carpeta temporal
    participant R as Directorios de los agentes
    M->>G: ejecuta tras cambiar componentes, temas o shell
    G->>G: deck_themes() y sprites
    G->>C: un mazo por tema e index.html
    M->>S: sync_skills.sh [--apply]
    S->>S: pruebas y ejemplos
    S->>G: --out carpeta temporal
    G->>X: catálogo nuevo
    S->>S: diff -rq entre temporal y catalog/
    alt son iguales
        S->>X: borra
        S->>R: rsync (simulado sin --apply)
    else hay diferencias
        S-->>M: catalog/ is stale, código 1
        S->>X: borra al salir
    end
```

- `build_catalog.py:component_parts` extrae de cada archivo los estilos, los enlaces a `assets/`, los scripts y la primera diapositiva. `build_deck` los inserta en `shells/deck.html`.
- Si un componente de la lista no tiene una diapositiva, el generador corta. Los temas se escriben de a uno, pero todos usan la misma lista, así que el corte ocurre en el primero, antes de escribir ningún mazo.
- La comprobación corre también sin `--apply`, y siempre antes de copiar: un catálogo viejo no llega a ningún agente. El script no lo regenera por su cuenta.
- El generador no borra archivos. Si se elimina un tema, su HTML viejo queda en `catalog/` y la comprobación falla hasta borrarlo a mano.

> Inferred: la carpeta temporal se crea dentro de la skill para que las rutas relativas (`build_catalog.py:main`, `prefix`) salgan iguales a las de `catalog/`; en otra ubicación, el `diff` marcaría diferencias falsas.

## Generar un sprite de íconos

```mermaid
sequenceDiagram
    autonumber
    actor U as Quien arma el mazo
    participant I as icons.py
    participant D as icon-nodes.json
    U->>I: sprite NOMBRE...
    I->>D: load("icon-nodes")
    D-->>I: trazos de cada ícono
    I->>I: quita nombres repetidos
    alt todos existen
        I-->>U: svg con un symbol por ícono, código 0
        U->>U: lo pega una vez después de body
    else falta un nombre
        I->>I: busca hasta 3 nombres parecidos
        I-->>U: icons: unknown ... y sugerencias, código 1
    end
```

- Se detiene en el primer nombre desconocido y no genera un sprite parcial. Si no hay nombres parecidos, omite la sugerencia.
- El error de nombre sale por stdout, igual que el sprite (`icons.py:main`). Al redirigir la salida a un archivo, hay que mirar el código de salida: el archivo puede contener el mensaje de error.
- `icons.py search PALABRA...` ayuda a encontrar el nombre: muestra hasta 20 resultados (`MAX_HITS`), primero los que coinciden por nombre.

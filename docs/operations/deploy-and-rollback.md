---
title: Publicar y volver atrás
owner: academic-slides-kit contributors
sources:
  - scripts/sync_skills.sh
  - scripts/export_public.sh
verified: TBD
status: current
---

# Publicar y volver atrás

El panorama de los dos destinos está en [despliegue](../architecture/deployment.md).

## Publicar la skill

```bash
./scripts/sync_skills.sh          # muestra qué cambiaría
./scripts/sync_skills.sh --apply  # escribe los cambios
```

```mermaid
sequenceDiagram
    autonumber
    actor P as Persona
    participant S as sync_skills.sh
    participant T as tools/
    participant R as Directorios de destino
    P->>S: --apply
    S->>T: pytest
    S->>T: check_deck.py sobre los ejemplos deck y guide
    S->>T: outline.py y check_deck.py sobre la guía de expositores
    S->>T: speaker_guide.py y build_catalog.py en rutas temporales
    alt falla un control o hay un archivo generado desactualizado
        S-->>P: error, sin copiar nada
    else todo pasa
        loop cada destino que existe
            S->>R: rsync --delete
        end
        S-->>P: lista de cambios
    end
```

El script copia el árbol de trabajo tal como está, no el último commit. Revisá `git status` antes de aplicar.

La copia no es atómica entre destinos: si `rsync` falla en uno, el script se detiene y los anteriores ya quedaron actualizados. Corregí la causa y volvé a ejecutarlo.

## Exportar el kit público

Solo desde el repositorio original, con los cambios ya en un commit:

```bash
export REPORT_CONTENT_ROOT=<carpeta privada con institution/private-terms.txt>
./scripts/export_public.sh <carpeta-nueva>            # exporta HEAD
./scripts/export_public.sh <carpeta-nueva> <commit>   # o un commit determinado
```

La segunda lista de términos está en el original y no se exporta, así que el script no funciona dentro del kit: ahí se niega con código 2.

Si informa datos privados, corregí cada ruta, hacé un commit y volvé a exportar. Antes de publicar, mirá los archivos binarios que lista y pedí una revisión independiente: el script solo conoce los términos de sus listas.

## Verificar

- **Skill:** volvé a correr `./scripts/sync_skills.sh`. Si los destinos están al día, no aparecen archivos debajo de cada ruta.
- **Kit público:** corré las pruebas y el primer mazo del [README](../../README.md) dentro de la carpeta exportada.

## Volver atrás

No hay copias de respaldo ni migraciones: la versión anterior sale de git.

```bash
git revert <commit>               # usá -m 1 si es un merge
./scripts/sync_skills.sh --apply  # vuelve a publicar la skill
```

Para el kit, exportá de nuevo después del `git revert` y publicá el resultado como un commit nuevo. Eso corrige la versión actual, pero no borra lo ya publicado: por eso la revisión va antes.

Los mazos ya entregados no cambian, porque cada entrega tiene su propia copia de los archivos.

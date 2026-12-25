# academic-slides-kit: documentación de arquitectura

Este repositorio mantiene la skill `academic-slides-flow`, con la que un agente de código arma diapositivas universitarias y guías de estudio. Esta carpeta explica cómo está hecha y por qué. Para **usarla**, la referencia completa es `AGENT_GUIDE.md`, en la raíz y en inglés. El kit público tiene además un sitio con páginas de uso en español e inglés, que también publica estos documentos.

## Por dónde empezar

- [Puesta en marcha local](operations/local-setup.md): requisitos, primer comando y problemas comunes.
- [Contexto del sistema](architecture/c4-context.md): quién usa la skill y con qué se conecta.
- [Glosario](glossary.md): qué significa cada término.

## Funcionalidades

| Funcionalidad | Qué hace |
|---|---|
| [outline](features/outline/README.md) | Lee el esquema aprobado y reparte tiempo y expositores ([datos](features/outline/data.md)) |
| [deck-runtime](features/deck-runtime/README.md) | Muestra, ajusta, anima e imprime un mazo ([flujos](features/deck-runtime/flows.md)) |
| [component-library](features/component-library/README.md) | Componentes, catálogo, íconos y recursos incluidos ([flujos](features/component-library/flows.md)) |
| [quality-checker](features/quality-checker/README.md) | Controles mecánicos antes de la revisión visual ([flujos](features/quality-checker/flows.md)) |
| [speaker-guide](features/speaker-guide/README.md) | Genera la guía de expositores desde las notas ([flujos](features/speaker-guide/flows.md)) |

## Decisiones

| ADR | Estado | Decisión |
|---|---|---|
| [0001](adr/0001-repositorio-como-fuente-de-verdad.md) | aceptado | El repositorio es la fuente de verdad |
| [0002](adr/0002-dos-aprobaciones-humanas.md) | aceptado | Dos aprobaciones humanas y ninguna más |
| [0003](adr/0003-contrato-de-tokens.md) | aceptado | Contrato de tokens entre temas y componentes |
| [0004](adr/0004-recursos-incluidos-localmente.md) | aceptado | Fuentes, KaTeX e íconos incluidos en el repositorio |
| [0005](adr/0005-densidad-por-defecto.md) | aceptado | Densidad por defecto con salida explícita |
| [0006](adr/0006-portal-con-lista-explicita.md) | obsoleto | Portal con lista explícita de páginas y archivos |
| [0007](adr/0007-formatos-de-entrega.md) | aceptado | Formatos de entrega fijos |
| [0008](adr/0008-elenco-propio-y-firma-de-pingo.md) | aceptado | Personajes propios y Pingo como firma, optativa |
| [0009](adr/0009-contenido-que-llena-la-diapositiva.md) | aceptado | El contenido se ajusta para llenar la diapositiva |
| [0010](adr/0010-guia-de-expositores-con-senales.md) | aceptado | La guía de expositores da señales, no un discurso |
| [0011](adr/0011-choques-sin-excepcion-por-etiqueta.md) | aceptado | Choques con el marco sin excepción para etiquetas |
| [0012](adr/0012-original-privado-y-kit-publico.md) | aceptado | Original privado y kit público |
| [0013](adr/0013-dos-documentos-y-sitio-del-kit.md) | aceptado | Dos documentos en el original y un sitio bilingüe en el kit |

## Operación

- [Despliegue](architecture/deployment.md): la skill instalada, el kit público y su sitio.
- [Publicar y volver atrás](operations/deploy-and-rollback.md): comandos y verificación.
- [Catálogo de errores](operations/errors.md): mensajes, causas y códigos de salida.

## Qué no existe, a propósito

No hay documentos de API, autenticación, configuración ni estados: el proyecto no tiene servidor ni usuarios, y sus herramientas no definen entidades con ciclo de vida. La única variable de entorno es `REPORT_CONTENT_ROOT`, que solo usa `scripts/export_public.sh`.

## Cómo mantenerla al día

Estos documentos se publican en el sitio del kit: enlazá solo a otros documentos de `docs/` y nombrá los demás archivos por su ruta, sin enlace.

Cada documento lista el código que describe (`sources`) y el commit contra el que se revisó (`verified`). Usá `/skill:architecture-docs check` para ver qué quedó desactualizado y `/skill:architecture-docs update` para corregirlo. En el kit público, `verified` figura como `TBD`, porque ese commit pertenece a la historia del original.

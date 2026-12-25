---
title: Glosario
owner: academic-slides-kit contributors
sources:
  - skills/academic-slides-flow/SKILL.md
  - skills/academic-slides-flow/references/flow.md
  - skills/academic-slides-flow/themes/deck-base.css
  - skills/academic-slides-flow/tools/check_deck.py
verified: TBD
status: current
---

# Glosario

| Término | Significado | No confundir con | En el código |
|---|---|---|---|
| Deck (mazo) | Presentación de 1920×1080 px para exponer. Se entrega como HTML animado y PDF estático | Guía | `data-mode="deck"` |
| Guide (guía) | Documento A4 vertical para leer a solas | Guía de expositores, que es un tipo particular de guía | `data-mode="guide"` |
| Guía de expositores | Guía con un panel por diapositiva: quién habla, cuánto tiempo y qué señales mirar | Notas del orador | `tools/speaker_guide.py` |
| Outline | Archivo de texto con una línea por diapositiva o página; se aprueba antes de armar nada | Índice del documento | `tools/outline.py` |
| Gate | Una de las dos aprobaciones humanas: el outline y la revisión visual del PDF | El checker, que es automático y no aprueba | `references/flow.md` |
| Shell | HTML base que se copia para empezar un mazo o una guía | Terminal | `shells/` |
| Tema | Hoja de estilos que define colores, letras y decoración | Componente | `themes/` |
| Tema probado o experimental | Un tema experimental pasa a probado cuando un mazo real aprueba el gate 2 | — | `DESIGN.md` |
| Componente | Fragmento de HTML y CSS reutilizable | Tema | `components/` |
| Contrato de tokens | Variables CSS que todo tema de mazo define y todo componente de mazo compartido usa | — | `themes/deck-base.css` |
| Distribución | Cómo se reparten el encabezado y el contenido: `top`, `split`, `split rev` o `center` | Componente | `themes/deck-base.css` |
| `.alt` | Diapositiva de fondo invertido para portada, sección o pregunta | — | `.slide.alt` |
| Relleno (fit) | Zoom que agranda o achica el contenido para ocupar el espacio libre | Escalado del escenario a la ventana | `assets/fit/fit.js` |
| Motion | Carácter de animación que declara cada tema | — | `--motion`, `assets/anim/anim.js` |
| `data-dense` | Marca que permite superar los límites normales de una diapositiva, hasta 60 palabras | — | `check_deck.py:MAX_DENSE_WORDS` |
| Señal (cue) | Palabras clave para mirar de reojo al exponer | Discurso, que la herramienta rechaza | `speaker_guide.py:read_cues` |
| Pingo | Pingüino guía del elenco. También firma cada diapositiva si `<html>` tiene `data-signature="pingo"` | Salchi, Capi y Lechu, el resto del elenco | `assets/anim/pingo.js` |
| `TIP` | Marca de un término que no está en la lista de fuentes del usuario | — | `SKILL.md` |
| Catálogo | Páginas generadas que muestran 39 componentes en los 12 temas de mazo | — | `catalog/` |
| Perfil | Reglas propias de un curso o de quien arma el mazo; tienen prioridad sobre las generales. Son privados y no se publican | El ejemplo público, `references/profile-example.md` | `references/profiles/` |
| Harvest | Llevar a la biblioteca un elemento que el usuario elogió | — | `SKILL.md` |
| Runtime | Directorio desde donde un agente carga la skill instalada | Este repositorio | `sync_skills.sh:TARGETS` |

# Academic Slides Kit

**Español** · [English](README.en.md)

Convierte tu material en una presentación universitaria o una guía de estudio: HTML armado con temas y componentes listos, y PDF. Trabaja como skill de agentes de código como Claude Code, Codex o Pi, y como herramientas de línea de comandos que podés usar a mano.

El kit resuelve el diseño, los tiempos y los controles mecánicos. Lo que dicen las diapositivas, y si están listas para mostrarse, lo decidís vos.

![Una portada de ejemplo en cada uno de los doce temas de mazo](docs/guia/temas.png)

## Requisitos

- Python 3, sin paquetes adicionales.
- Brave, Chromium o Google Chrome, para el PDF y los controles de desborde.
- Poppler (`pdftoppm`), para las miniaturas: `poppler-utils` en Debian y Ubuntu, `poppler` en Arch y Homebrew.
- `pytest` y `rsync`, solo para instalar la skill. `pytest-xdist` es opcional: corre las pruebas en paralelo.

Se probó en Linux, con Python 3.14 y Chromium.

## Primer mazo

Cloná este repositorio y corré esto desde su raíz:

```bash
SKILL="$PWD/skills/academic-slides-flow"
DECK="$HOME/my-first-deck"

mkdir -p "$DECK"
cp -r "$SKILL/themes" "$SKILL/assets" "$DECK/"
sed 's|"\.\./|"|g' "$SKILL/shells/deck.html" > "$DECK/index.html"   # los enlaces parten de la carpeta del mazo

"$SKILL/tools/render.sh" "$DECK/index.html"
python3 "$SKILL/tools/check_deck.py" "$DECK/index.html" --mode deck --expect 1 --dom
```

Abrí `index.html` en el navegador para presentar; al lado queda `index.pdf`. Para ver una exposición completa, abrí `skills/academic-slides-flow/examples/deck/index.html`.

## Instalar la skill

```bash
python3 -m venv .venv && .venv/bin/pip install pytest pytest-xdist   # una sola vez
./scripts/sync_skills.sh                                             # simulación
./scripts/sync_skills.sh --apply                                     # escribe los cambios
```

Copia la skill a `~/.claude/skills`, `~/.codex/skills` y `~/.pi/agent/skills`; omite las carpetas que no existen y reemplaza lo que hayas editado en esas copias. Después pedile a tu agente un mazo o una guía: te va a consultar dos veces, por el outline y por el PDF.

## Documentación

- **El sitio de este repositorio**, en español e inglés: uso, temas, guías, calidad y arquitectura (esta última, solo en español). El enlace está en la sección *About* de GitHub.
- [`AGENT_GUIDE.md`](AGENT_GUIDE.md): la referencia completa, en inglés, para agentes y desarrolladores.
- [`docs/`](docs/README.md): arquitectura, decisiones y operación, en español.

## Contribuir

Se aceptan issues y pull requests. Cambiá la skill solo en `skills/`, corré las pruebas antes de abrir una pull request y no incluyas personas, instituciones ni cursos reales. Los pasos están en [`docs/portal/contribuir.qmd`](docs/portal/contribuir.qmd).

## Licencias

El kit tiene licencia MIT: ver [LICENSE](LICENSE). Incluye archivos de terceros con sus propias licencias:

| Archivos | Licencia |
| --- | --- |
| KaTeX 0.16.22, con sus fuentes | MIT; texto en `assets/katex/LICENSE` |
| Lucide 1.56.0 | ISC, y MIT en los íconos derivados de Feather; texto en `assets/icons/lucide/LICENSE` |
| Barlow, Graduate, Space Grotesk, IBM Plex Sans, IBM Plex Mono, Caladea, Inter, Fira Code, Iosevka Term, Noto Sans Mono | SIL OFL 1.1 |
| C059, Nimbus Sans Narrow (URW) | AGPL 3.0, con una excepción para las fuentes incluidas en archivos PostScript o PDF; código fuente: <https://github.com/ArtifexSoftware/urw-base35-fonts> |
| DejaVu Sans | Licencias de Bitstream Vera y Arev; los cambios de DejaVu son de dominio público |

Las rutas son relativas a `skills/academic-slides-flow/`. Los textos de las licencias de fuentes están en `assets/fonts/licenses/`: conservá esa carpeta junto a las fuentes cuando compartas un mazo en HTML. Los archivos de fuentes son subconjuntos latinos en formato WOFF2.

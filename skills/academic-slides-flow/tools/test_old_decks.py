"""Decks keep their own copy of the component styles, so shared files (themes, assets/fit) must also serve markup
written before a component changed. Each slide here carries the older component rules that a delivered deck has."""
import json
import re
import subprocess

import pytest

import build_catalog
from test_fit import BROWSER, SKILL, styles

LONG = "".join(f'<li><span class="dot">{i}</span>Una idea de cierre que ocupa la línea entera de la diapositiva {i}</li>' for i in range(1, 5))
# Component rules as they were before labels kept their words whole and before --k-ink existed.
OLD_STYLE = """<style>
  :where(.old.deck-case-map .case-map) { grid-template-columns: minmax(0, 1fr) 160px minmax(0, 1fr) 160px minmax(0, 1fr); }
  :where(.old .case-node strong, .old .pipeline-flow .lbl, .old .stair-steps .lbl) { overflow-wrap: anywhere; }
  :where(.old .pipeline-flow, .old .stair-steps) { grid-auto-columns: minmax(0, 1fr); }
</style>"""
STAGES = "".join(f'<li class="stage {k}"><span class="tag">Etapa</span><span class="lbl">{w}</span></li>' for k, w in (("k1", "Petición"), ("k2", "Respuesta"), ("k3", "Confirmación")))
STEPS = "".join(f'<li style="--r: {i}"><span class="n">{i + 1}</span><span class="lbl">{w}</span></li>' for i, w in enumerate(("Reglas", "Requisitos", "Planificación", "Implementación")))
NODES = '<div class="case-link">une</div>'.join(f'<div class="case-node"><p class="case-role">Rol</p><strong>{w}</strong><p>Detalle</p></div>' for w in ("Lector", "Préstamo", "Ejemplar"))
MARKS = "".join(f'<li class="node" style="--k: var(--{k}); --k-ink: initial"><span class="pt">1</span></li>' for k in ("a1", "a2", "a3"))
WIDE = "".join(f'<li class="stage"><span class="tag">Etapa</span><span class="lbl">{w}</span></li>' for w in ("Especificación", "Planificación", "Implementación", "Verificación", "Documentación"))
WIDE_NODES = NODES.replace("Lector", "Especificación").replace("Préstamo", "Implementación").replace("Ejemplar", "Documentación")
HEAD = '<p class="kicker">Materia</p><h1 class="title sm">Un título</h1>'
SLIDES = f"""
<section class="slide active" id="footer">{HEAD}<ol class="recap">{LONG}</ol><div class="foot"><span>Materia</span><span class="page">01</span></div></section>
<section class="slide old deck-case-map" id="case">{HEAD}<div class="case-map">{NODES}</div></section>
<section class="slide old" id="pipeline">{HEAD}<ol class="pipeline-flow">{STAGES}</ol></section>
<section class="slide old" id="stairs">{HEAD}<ol class="stair-steps">{STEPS}</ol></section>
<section class="slide" id="marks">{HEAD}<ol class="rail-timeline">{MARKS}</ol><p class="probe" style="color: var(--a2)">a2</p></section>
<section class="slide" id="unrelated">{HEAD}<ol class="rail-timeline"><li class="node" style="--k: #0A7D3C; border-color: var(--a2); --probe: 1"><span class="pt">1</span></li></ol></section>
<section class="slide" id="script">{HEAD}<ol class="demo-script k3"><li>1</li></ol><ol class="demo-script k1"><li>1</li></ol><ul class="stat-rows"><li>1</li></ul></section>
<section class="slide" id="inline">{HEAD}<ol class="rail-timeline"><li class="node" style="--k: var(--a2)"><span class="pt">1</span></li></ol></section>
"""
# Where assets/fit does nothing (inverse slides, decks from before it existed) nothing may leave the slide.
UNFITTED = f"""
<section class="slide wide old{{alt}}">{HEAD}<ol class="pipeline-flow">{WIDE}</ol></section>
<section class="slide wide old deck-case-map{{alt}}">{HEAD}<div class="case-map">{WIDE_NODES}</div></section>
<section class="slide wide{{alt}}">{HEAD}<ol class="pipeline-flow">{WIDE}</ol></section>
<section class="slide wide deck-case-map{{alt}}">{HEAD}<div class="case-map">{WIDE_NODES}</div></section>
"""
REPORT = """<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  const q = (s) => document.querySelector(s), split = [];
  document.querySelectorAll(".old:not(.wide) :is(strong, .lbl)").forEach((el) => {
    const range = document.createRange(); range.selectNodeContents(el);
    const card = el.closest(".case-node, .stage, li").getBoundingClientRect(), text = range.getBoundingClientRect();
    if (range.getClientRects().length > 1) split.push(el.textContent);
    else if (text.left < card.left || text.right > card.right) split.push(el.textContent + " leaves its card");
  });
  const off = [...document.querySelectorAll(".wide")].flatMap((slide, i) => [...slide.querySelectorAll(".stage, .case-node")]
    .filter((el) => el.getBoundingClientRect().right > slide.getBoundingClientRect().right - 40).map((el) => i + " " + el.textContent));
  const pre = document.createElement("pre");
  pre.id = "report";
  pre.textContent = JSON.stringify({ off, script: [...document.querySelectorAll("#script .demo-script")].map((el) => getComputedStyle(el).getPropertyValue("--dot-fg")), cards: [...document.querySelectorAll("#script li")].map((el) => getComputedStyle(el).borderTopWidth + " " + getComputedStyle(el).backgroundColor), rootfg: getComputedStyle(document.documentElement).getPropertyValue("--dot-fg"), inline: getComputedStyle(q("#inline .node")).getPropertyValue("--k-ink"), unrelated: getComputedStyle(q("#unrelated .node")).getPropertyValue("--k-ink"), split, foot: q("#footer .foot").getBoundingClientRect().top - q("#footer .recap").getBoundingClientRect().bottom,
    marks: [...document.querySelectorAll("#marks .pt")].map((el) => getComputedStyle(el).color), a2: getComputedStyle(q(".probe")).color, a2ink: getComputedStyle(document.documentElement).getPropertyValue("--a2-ink"),
    zooms: ["footer", "case", "pipeline", "stairs"].map((id) => +q("#" + id + " > .fit").style.zoom) });
  document.body.append(pre);
}, 50)));
</script>"""


REPORT_OFF = """<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  const cards = [...document.querySelectorAll(".stage, .case-node")], pre = document.createElement("pre");
  pre.id = "report";
  pre.textContent = JSON.stringify({ cards: cards.length,
    off: cards.filter((el) => el.getBoundingClientRect().right > el.closest(".slide").getBoundingClientRect().right - 40).map((el) => el.textContent) });
  document.body.append(pre);
}, 50)));
</script>"""


def render(tmp_path, theme: str, slides: str, report: str, fit: bool = True) -> dict:
    for name in ("themes", "assets"):
        (tmp_path / name).symlink_to(SKILL / name, target_is_directory=True)
    shell = (SKILL / "shells/deck.html").read_text(encoding="utf-8")
    html = re.sub(r"themes/(?!deck-base)[\w-]+\.css", f"themes/{theme}.css", shell)
    if not fit:
        html = re.sub(r'<script src="[^"]*fit\.js"></script>', "", html)
    html = html.replace("</head>", styles("recap", "deck-case-map", "pipeline-flow", "stair-steps", "rail-timeline") + OLD_STYLE + "</head>", 1)
    html = re.sub(r'<div id="stage">.*?<div id="notes"></div>', lambda _: f'<div id="stage">{slides}<div id="notes"></div>', html, count=1, flags=re.S)
    page = tmp_path / "deck/index.html"
    page.parent.mkdir()
    page.write_text(html.replace("</body>", report + "</body>"), encoding="utf-8")
    proc = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--window-size=1920,1080", "--virtual-time-budget=6000",
                           "--dump-dom", page.as_uri() + "?print"], text=True, capture_output=True, timeout=60)
    match = re.search(r'<pre id="report">(.*?)</pre>', proc.stdout, re.S)
    assert match, proc.stderr[-2000:]
    return json.loads(match[1])


@pytest.mark.skipif(not BROWSER, reason="needs a headless Chromium")
@pytest.mark.parametrize("theme", build_catalog.deck_themes())
def test_old_component_styles_with_the_current_shared_files(tmp_path, theme):
    report = render(tmp_path, theme, SLIDES + UNFITTED.format(alt=" alt"), REPORT)
    assert report["split"] == [], "words split across lines"
    assert report["off"] == [], "cards leave an inverse slide"
    assert min(report["zooms"]) > 0.6
    assert report["foot"] >= 0, "content runs into the footer"
    assert set(report["script"]) == {report["rootfg"]}, "the older demo-script has no .k1 or .k3: its results stay on accent 2"
    if theme == "pop":
        assert all(float(card.split("px")[0]) > 5 and card.endswith("rgb(255, 255, 255)") for card in report["cards"]), "the comic cards lost their white panel and outline"
    assert report["inline"] == report["a2ink"], "an inline category has no text color"
    assert report["unrelated"] != report["a2ink"], "an unrelated accent changed the text color"
    if theme in ("cuaderno", "editorial", "pizarra", "retro", "terminal"):  # markers written in their category color
        assert report["marks"][1] == report["a2"] and len(set(report["marks"])) == 3


@pytest.mark.skipif(not BROWSER, reason="needs a headless Chromium")
@pytest.mark.parametrize("theme", build_catalog.deck_themes())
def test_decks_from_before_assets_fit_keep_every_card_on_the_slide(tmp_path, theme):
    report = render(tmp_path, theme, UNFITTED.format(alt=""), REPORT_OFF, fit=False)
    assert report["cards"] == 16 and report["off"] == []

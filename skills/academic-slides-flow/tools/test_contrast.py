"""Accent-colored text stays readable on a projector: the real catalog deck is rendered in every theme
and each visible text is compared with the background it actually sits on (WCAG contrast).

Skipped on purpose: .notes and aria-hidden glyphs (never read on the slide), SVG text over drawn shapes
(except chart-line axis labels, which sit directly on the slide) and text over a url() background image. Gradients are ignored and the
solid color below them is used: the themes only draw rails, crop marks and halftone dots with them."""
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pytest

import build_catalog
from test_fit import BROWSER, SKILL, styles

SMALL, LARGE = 4.5, 3.0  # contrast below 32 px, and from 32 px up

# Category variants the catalog demos do not show.
CARDS = """<ul class="stat-cards"><li class="k1"><span class="big">1</span><span class="lbl">Uno</span></li>
  <li class="k2"><span class="big">2</span><span class="lbl">Dos</span></li><li class="k3"><span class="big">3</span><span class="lbl">Tres</span></li></ul>"""
ROWS = """<ul class="stat-rows"><li class="k1"><span class="big">1</span><span class="lbl">Uno</span></li>
  <li class="k2"><span class="big">2</span><span class="lbl">Dos</span></li><li><span class="big">3</span><span class="lbl">Tres</span></li></ul>"""
RAIL = "".join(f'<li class="node {k}"><span class="pt">1</span><span class="lbl">Paso</span><span class="chip">1 min</span></li>'
               for k in ("k1", "k2", "k3"))
FRAMES = "".join(f'<figure class="terminal-frame {k}"><div class="bar"><span class="ttl">$ orden</span></div><pre><code><span class="hl">200 OK'
                 f'<b class="pin">1</b></span></code></pre></figure><figure class="browser-frame {k}"><div class="bar"><span class="url">example.org</span></div>'
                 f'<div class="shot"><b class="pin">1</b></div></figure><figure class="sheet-frame {k}"><figcaption class="sheet-title"><span class="fig">FIG. 1</span>'
                 '<span class="tabs"><span class="tab on">C1</span><span class="tab">C2</span></span><span class="legend"><span><b class="pin">1</b>Capa</span></span></figcaption></figure>' for k in ("k1", "k2", "k3"))
COMMANDS = "".join(f'<div class="demo-cmd {k}"><div class="cmd-bar"><span class="live">En vivo</span><span class="cmd-note">o respaldo</span></div>'
                   '<pre><code><b>$</b> make demo</code></pre><div class="expect-row"><span class="lbl">Esperado</span><code>200</code></div></div>'
                   for k in ("k1", "k2", "k3"))
HEAD = '<p class="kicker">Materia</p><h1 class="title sm">Con <span class="a">acento</span></h1>'
INKS = "".join(f'<p style="font-size: 26px; color: var(--{k}-ink)">Texto {k}</p>' for k in ("a1", "a2", "a3"))
VARIANTS = "".join(f'<section class="slide{alt}" data-component="ink{alt}">{HEAD}{INKS}</section>' for alt in ("", " alt"))
VARIANTS += "".join(f'<section class="slide" data-component="{name}">{HEAD}{body}</section>' for name, body in (
    ("stat-cards", CARDS), ("stat-rows", ROWS), ("rail-variants", f'<ol class="rail-timeline">{RAIL}</ol>')))
VARIANTS += f'<section class="slide" data-component="frame-variants">{HEAD}<div style="columns: 3">{FRAMES}</div></section>'
VARIANTS += f'<section class="slide" data-component="demo-cmd-variants">{HEAD}{COMMANDS}</section>'
# Numbered markers on an inverse slide, and a category picked with an inline --k instead of a class.
DOTS = "".join(f'<li><span class="dot">{i}</span>Idea</li>' for i in (1, 2, 3))
VARIANTS += "".join(f'<section class="slide alt" data-component="alt-{name}">{HEAD}<ol class="{name}">{DOTS}</ol></section>' for name in ("recap", "flow-steps"))
INLINE = re.sub(r'class="([\w-]+) k(\d)"', r'class="\1" style="--k: var(--a\2)"', FRAMES + "|" + COMMANDS).split("|")
VARIANTS += f'<section class="slide" data-component="frames-inline-k">{HEAD}<div style="columns: 3">{INLINE[0]}</div></section>'
VARIANTS += f'<section class="slide" data-component="demo-cmd-inline-k">{HEAD}{INLINE[1]}</section>'
SCRIPTS = "".join(f'<ol class="demo-script" style="--k: var(--{k})"><li><b class="pin">1</b><span class="step-line"><span class="verb">POST</span>/api/</span>'
                  '<span class="expect ok">201</span><code class="body">datos</code></li></ol>' for k in ("a1", "a2", "a3"))
VARIANTS += f'<section class="slide" data-component="demo-script-inline-k">{HEAD}{SCRIPTS}</section>'
# A colored panel next to evidence of every other category.
VARIANTS += "".join(f'<section class="slide block-split" data-component="mix-{k}-{name}" style="--blk: var(--{k})"><div class="block-panel"><p class="kicker block-role">Rol</p>'
                    f'<h1 class="title sm">Bloque</h1></div><div class="block-main">{body}</div></section>' for k in ("a1", "a2", "a3")
                    for name, body in (*((kind, "".join(re.findall(rf'<figure class="{kind}-frame.*?</figure>', FRAMES))) for kind in ("terminal", "browser", "sheet")), ("commands", COMMANDS), ("scripts", SCRIPTS), ("recap", f'<ol class="recap">{DOTS}</ol>')))
VARIANTS += "".join(f'<section class="slide block-split" data-component="block-{k}" style="--blk: var(--{k})"><div class="block-panel">'
                    f'<p class="kicker block-role">Rol</p><h1 class="title sm">Bloque</h1><p class="lead">Contexto</p></div></section>' for k in ("a1", "a3"))

REPORT = """
<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  document.head.insertAdjacentHTML("beforeend", "<style>* { pointer-events: auto !important; animation: none !important; transition: none !important; }</style>");
  const ctx = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d", { willReadFrequently: true });
  const cache = {};
  const rgba = (color) => cache[color] ||= (() => {  // the canvas understands every color syntax the browser computes
    ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = color; ctx.fillRect(0, 0, 1, 1);
    const d = ctx.getImageData(0, 0, 1, 1).data;
    return [d[0], d[1], d[2], d[3] / 255];
  })();
  const lum = (c) => c.map((v) => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + .05) / (y + .05); };
  const hex = (c) => "#" + c.map((v) => Math.round(v).toString(16).padStart(2, "0")).join("");
  const opacity = (el) => { let o = 1; for (; el; el = el.parentElement) o *= getComputedStyle(el).opacity; return o; };
  // Box of an absolutely positioned pseudo-element (the only kind the themes paint behind text).
  const pseudoBox = (el, cs) => {
    if (cs.position !== "absolute") return null;
    const r = el.getBoundingClientRect(), own = getComputedStyle(el), z = el.currentCSSZoom || 1;
    const w = parseFloat(cs.width) * z, h = parseFloat(cs.height) * z;
    const [dx, dy] = (cs.translate === "none" ? "0px" : cs.translate).split(" ").concat("0px").map((v, i) => parseFloat(v) * (v.endsWith("%") ? [w, h][i] / 100 : z));
    const left = r.left + (parseFloat(own.borderLeftWidth) + parseFloat(cs.left)) * z + dx, top = r.top + (parseFloat(own.borderTopWidth) + parseFloat(cs.top)) * z + dy;
    return { left, top, right: left + w, bottom: top + h };
  };
  const holds = (b, x, y) => b && x >= b.left && x <= b.right && y >= b.top && y <= b.bottom;
  // What the eye gets at a point: `ink` over everything painted below the text of `el`, and that ground alone.
  // Null when the ground is an image. A pseudo-element thinner than 12px is a rule or a strike, not a ground.
  const seen = (el, ink, x, y, layers, outside) => {
    const stack = document.elementsFromPoint(x, y).filter((n) => !outside || !el.contains(n)), at = stack.indexOf(el), chain = [];
    for (let n = el; n; n = n.parentElement) chain.push(n);
    const front = [0, 0, 0, 0], ground = [0, 0, 0, 0];
    const under = (acc, c, alpha = 1) => { const a = (1 - acc[3]) * c[3] * alpha; for (let i = 0; i < 3; i++) acc[i] += c[i] * a; acc[3] += a; };
    const paint = (c, alpha) => { under(front, c, alpha); under(ground, c, alpha); };
    under(front, ink);
    layers.forEach((c) => paint(c));
    for (const node of at >= 0 ? stack.slice(at) : outside ? stack : chain) {
      if (node.closest("svg") && !node.contains(el)) continue;
      const cs = getComputedStyle(node), group = node.contains(el);
      if (cs.backgroundImage.includes("url(")) return null;
      const o = group ? 1 : opacity(node);
      for (const which of ["::after", "::before"]) {
        const ps = getComputedStyle(node, which), box = ps.content !== "none" && ps.clipPath === "none" && pseudoBox(node, ps);
        if (holds(box, x, y) && Math.min(box.right - box.left, box.bottom - box.top) >= 12) paint(rgba(ps.backgroundColor), o * ps.opacity);
      }
      paint(rgba(cs.backgroundColor), o);
      if (group) for (const acc of [front, ground]) for (let i = 0; i < 4; i++) acc[i] *= cs.opacity;  // group opacity fades text and ground together
    }
    paint([255, 255, 255, 1]);
    return [front.slice(0, 3), ground.slice(0, 3)];
  };
  const out = [];
  const check = (slide, el, cs, x, y, text, layers, outside) => {
    const inks = [el instanceof SVGTextElement ? cs.fill : cs.webkitTextFillColor];
    if (parseFloat(cs.webkitTextStrokeWidth) >= 2) inks.push(cs.webkitTextStrokeColor);  // an outlined glyph reads by its outline
    const pairs = inks.map((c) => seen(el, rgba(c), x, y, layers, outside));
    if (!pairs[0]) return;
    const [front, ground] = pairs.sort((a, b) => ratio(...b) - ratio(...a))[0];
    const size = parseFloat(cs.fontSize) * Math.min(1, el.currentCSSZoom || 1);
    out.push({ slide: slide.dataset.component || slide.id, el: [el.tagName.toLowerCase(), ...el.classList].join("."),
      fit: !!el.closest(".slide > .fit"), text: text.trim().slice(0, 24), size: Math.round(size), ratio: +ratio(front, ground).toFixed(2), color: hex(front), bg: hex(ground) });
  };
  document.querySelectorAll(".slide").forEach((slide) => {
    slide.scrollIntoView();
    slide.querySelectorAll("*").forEach((el) => {
      if (el.closest("svg") && !el.matches(".chart-line text:is(.tick, .ttl)")) return;
      if (el.closest(".notes, [aria-hidden=true], .katex-mathml, script, style") || !el.checkVisibility({ visibilityProperty: true })) return;
      const cs = getComputedStyle(el);
      const node = [...el.childNodes].find((n) => n.nodeType === 3 && n.data.trim());
      if (node && opacity(el) > 0) {
        const range = document.createRange(); range.selectNodeContents(node);
        const r = [...range.getClientRects()].find((b) => b.width > 1 && b.height > 1);
        if (r) check(slide, el, cs, r.left + r.width / 2, r.top + r.height / 2, node.data, []);
      }
      for (const which of ["::before", "::after"]) {
        const ps = getComputedStyle(el, which), content = (ps.content.match(/"((?:[^"\\\\]|\\\\.)*)"/) || [])[1];
        if (!content || !content.trim() || !opacity(el) || ps.display === "none") continue;
        const r = el.getBoundingClientRect(), b = pseudoBox(el, ps);
        const x = b ? (b.left + b.right) / 2 : r.left + Math.min(12, r.width / 2), y = b ? (b.top + b.bottom) / 2 : r.top + r.height / 2;
        check(slide, el, ps, x, y, which + " " + content, [rgba(ps.backgroundColor)], b && !holds(r, x, y));  // an arrow between cards sits on the slide
      }
    });
  });
  const pre = document.createElement("pre");
  pre.id = "contrast-report";
  pre.textContent = JSON.stringify(out);
  document.body.append(pre);
}, 50)));
</script>
"""


def answered(quiz: str) -> str:
    """The quiz slide after a wrong pick: right option .ok, wrong one .no, the rest dimmed."""
    return (quiz.replace('class="quiz-choice"', 'class="quiz-choice done"').replace('data-opt="b"', 'data-opt="b" class="ok"')
            .replace('data-opt="a"', 'data-opt="a" class="no"').replace('<section class="slide', '<section data-component="quiz-answered" class="slide'))


def measure(page) -> list[dict]:
    proc = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--window-size=1920,1080", f"--user-data-dir={page.parent / page.stem}",
                           "--virtual-time-budget=6000", "--dump-dom", page.as_uri() + "?print"], text=True, capture_output=True, timeout=60)
    match = re.search(r'<pre id="contrast-report">(.*?)</pre>', proc.stdout, re.S)
    assert match, f"no contrast report ({BROWSER} exit {proc.returncode})\n{proc.stderr[-2000:]}"
    return json.loads(match[1].replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&"))


@pytest.fixture(scope="module")
def reports(tmp_path_factory):
    root = tmp_path_factory.mktemp("contrast")
    (root / "assets").symlink_to(SKILL / "assets", target_is_directory=True)  # the shell loads ../assets/fit and ../assets/anim
    out = root / "catalog"
    build_catalog.main(["--out", str(out)])
    quiz = build_catalog.SLIDE.search((SKILL / "components/quiz-choice.html").read_text(encoding="utf-8"))[0]
    pages = [out / f"{theme}.html" for theme in build_catalog.deck_themes()]
    for page in pages:
        deck = page.read_text(encoding="utf-8").replace("</head>", styles("stat-cards") + "</head>", 1)
        variants = VARIANTS + answered(quiz)
        if page.stem == "retro":
            captions = "".join(f'<figure class="{kind}-frame {k}"><figcaption class="bar"><span class="{label}">Fuente</span></figcaption></figure>'
                               for kind, label in (("browser", "url"), ("terminal", "ttl")) for k in ("k1", "k2", "k3"))
            variants += f'<section class="slide alt" data-component="alt-captions">{HEAD}{captions}</section>'
        deck = deck.replace('<div id="notes"></div>', variants + '<div id="notes"></div>', 1)
        page.write_text(deck.replace("</body>", REPORT + "</body>"), encoding="utf-8")
    with ThreadPoolExecutor(6) as pool:
        return dict(zip((p.stem for p in pages), pool.map(measure, pages)))


@pytest.mark.skipif(not BROWSER, reason="needs a headless Chromium")
@pytest.mark.parametrize("theme,labels", [("pizarra", {"span.hl"}), ("plano-menta", {"text.tick", "text.ttl"})])
def test_projected_details_have_full_contrast(reports, theme, labels):
    details = [t for t in reports[theme] if t["el"] in labels and t["slide"] in
               {"evidence-frame", "frame-variants", "frames-inline-k", "chart-line"}]
    assert {t["el"] for t in details} == labels
    assert not [(t["slide"], t["text"], t["ratio"]) for t in details if t["ratio"] < SMALL]


@pytest.mark.skipif(not BROWSER, reason="needs a headless Chromium")
@pytest.mark.parametrize("theme", build_catalog.deck_themes())
def test_text_is_readable_on_its_background(reports, theme):
    report = reports[theme]
    if theme == "retro":
        assert sum(t["slide"] == "alt-captions" and t["text"] == "Fuente" for t in report) == 6
    assert len({t["slide"] for t in report}) > len(build_catalog.COMPONENTS), "slides were not measured"
    assert any(t["fit"] for t in report), "assets/fit did not run"
    low = [t for t in report if t["ratio"] < (SMALL if t["size"] < 32 else LARGE)]
    assert not low, f"{len(low)} texts below contrast in {theme}:\n" + "\n".join(
        f"  {t['ratio']:.2f} {t['slide']} {t['el']} «{t['text']}» {t['size']}px {t['color']} on {t['bg']}" for t in low)

"""demo-script and block-opener read from the back row: both demos and the markup of delivered decks are rendered in
every deck theme and the settled layout is measured. Text sizes are effective ones: a 1em box is put inside the element
and its client rect is read, because the computed font-size ignores the zoom of assets/fit."""
import html
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pytest

import build_catalog
from test_fit import BROWSER, SKILL, styles

STEP, SUPPORT, RESULT = 44, 30, 90   # effective px of method + path, of any other text, and of the expected status
OLD_SIZES = {"old-demo": (42, 22), "old-backup": (42, 22), "old-five": (27, 19)}  # step and smallest text of older markup, retro being
                                     # the tightest theme; they were (26, 16), (39, 23) and (20, 15) before the redesign
EVIDENCE = .8                        # share of the free right side that the block evidence covers

HEAD = '<p class="kicker">Demo</p><h1 class="title sm">Crear y repetir</h1>'
LINK = '<a class="demo-link fx" href="http://127.0.0.1:8000/docs/" target="_blank" rel="noopener"><span class="go"></span>Abrir Swagger · 127.0.0.1:8000/docs/</a>'
COMMAND = """<div class="demo-cmd fx"><div class="cmd-bar"><span class="live">En vivo</span><span class="cmd-note">o capturas de respaldo</span></div>
<pre><code><b>$</b> curl -i http://127.0.0.1:8000/health/</code></pre>
<div class="expect-row"><span class="lbl">Esperado</span><code>200 OK · {"status": "ok"}</code></div></div>"""
SHOT = ('<figure class="browser-frame compact"><div class="bar"><span class="url">example.org/docs/</span></div><div class="shot">'
        '<svg viewBox="0 0 800 420"><rect width="800" height="420" fill="#ccc"/></svg></div></figure>')


def steps(count: int, path: str = "/api/v1/items/") -> str:
    return '<ol class="demo-script">' + "".join(
        f'<li class="fx"><b class="pin">{i}</b><span class="step-line"><span class="verb">{"POST" if i % 2 else "DELETE"}</span>{path}</span>'
        f'<span class="expect {"ok" if i % 2 else "no"}">{"201" if i % 2 else "409"}</span><code class="body">{{"nombre": "demo"}}</code></li>'
        for i in range(1, count + 1)) + "</ol>"


def block(title: str, main: str) -> str:
    return (f'<div class="block-panel"><p class="kicker block-role">Primera parte · Ana</p><h1 class="title sm">{title}</h1>'
            f'<p class="lead">Una línea de contexto.</p></div><div class="block-main">{main}</div>')


def terminal(*lines: str) -> str:
    return ('<figure class="terminal-frame k2 fx"><div class="bar"><i></i><i></i><i></i><span class="ttl">$ ejemplo</span></div><pre><code>'
            + "".join(f"<span>{line}</span>" for line in lines) + '<span class="hl">200 OK<b class="pin">1</b></span></code></pre></figure>')


OLD = {
    "old-demo": HEAD + LINK + steps(2) + COMMAND,
    "old-phrase": HEAD + '<ol class="demo-script"><li class="fx"><b class="pin">1</b><span class="step-line"><span class="verb">GET</span>/login/</span>'
                  '<span class="expect ok">se ve el formulario</span><code class="body">sin sesión</code></li><li class="fx"><b class="pin">2</b>'
                  '<span class="step-line"><span class="verb">POST</span>/libros/</span><span class="expect no">409 Conflict</span><code class="body">otra vez</code></li></ol>',
    "old-five": HEAD + LINK + steps(5, "/api/v1/reservas/{id}/confirmacion/"),
    "old-backup": HEAD + f'<div style="display: grid; grid-template-columns: 1.3fr 1fr; gap: 56px">{steps(3)}<div class="demo-backup"><span class="backup-tag">Respaldo</span>{SHOT}</div></div>',
    "old-kinds": HEAD + "".join(steps(1).replace('"demo-script"', f'"demo-script {k}"') for k in ("k1", "k2", "k3")),
    "old-block": block("Un título que afirma algo", terminal("GET /health/")),
    "old-block-long": block("Un título que afirma algo", terminal("GET /api/v1/reservas/42/", "Authorization: Bearer •••", "X-Request-ID: demo-0001-0002-0003", "HTTP/1.1")),
    "old-block-two": block("Un título que afirma algo", terminal("GET /health/", "Accept: */*") + terminal("GET /docs/", "Accept: */*")),
}

REPORT = """<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  const em = (el) => {
    const probe = document.createElement("i");
    probe.style.cssText = "display: inline-block; position: absolute; width: 1px; height: 1em; font-size: 1em; padding: 0; border: 0";
    el.append(probe);
    const height = probe.getBoundingClientRect().height;
    probe.remove();
    return Math.round(height * 10) / 10;
  };
  const ctx = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d", { willReadFrequently: true });
  const lum = (color) => { // the canvas understands every color syntax the browser computes
    ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = color; ctx.fillRect(0, 0, 1, 1);
    return [...ctx.getImageData(0, 0, 1, 1).data].slice(0, 3).map((v) => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4)
      .reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
  };
  const ratio = (el) => {
    const cs = getComputedStyle(el), [a, b] = [lum(cs.color), lum(cs.backgroundColor)].sort((x, y) => y - x);
    return Math.round((a + .05) / (b + .05) * 100) / 100;
  };
  const out = {};
  document.querySelectorAll(".slide").forEach((slide) => {
    const r = slide.getBoundingClientRect(), cs = getComputedStyle(slide), item = { size: {}, small: [], outside: [], overlap: [], clipped: [] }, texts = [];
    const all = (s) => [...slide.querySelectorAll(s)];
    for (const [name, s] of Object.entries({ step: ".step-line", body: ".body", result: ".demo-script .expect", command: ".demo-cmd pre", link: ".demo-link" }))
      item.size[name] = all(s).map(em);
    const right = r.right - parseFloat(cs.paddingRight), bottom = r.bottom - parseFloat(cs.paddingBottom), top = r.top + parseFloat(cs.paddingTop);
    const walk = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
    for (let node; (node = walk.nextNode());) {
      const el = node.parentElement;
      if (!node.data.trim() || el.closest(".notes, .foot, svg")) continue;
      const range = document.createRange(); range.selectNodeContents(node);
      for (const b of range.getClientRects()) // glyph boxes are taller than the ink: trim a fifth on each side
        texts.push({ el, t: node.data.trim(), l: b.left, r: b.right, y: b.top + b.height * .2, b: b.bottom - b.height * .2 });
    }
    // Sizes after the walk, so the probes do not disturb it.
    new Set(texts.map((t) => t.el)).forEach((el) => { if (!el.closest(".kicker, .title, .pin")) item.small.push([em(el), el.textContent.trim().slice(0, 30)]); });
    item.small.sort((a, b) => a[0] - b[0]).splice(3);
    all(".fit, .fit *, .block-main, .block-main *").forEach((el) => {
      const b = el.getBoundingClientRect();
      if (b.width && (b.right > right + 8 || b.bottom > bottom + 4 || b.top < top - 4))
        item.outside.push(`${el.tagName}.${el.getAttribute("class")} ${Math.round(b.right - r.left)},${Math.round(b.bottom - r.top)}`);
    slide.querySelectorAll(".expect").forEach((el) => {  // a phrase keeps the margin of its box
      const range = document.createRange(); range.selectNodeContents(el);
      if (range.getBoundingClientRect().right > el.getBoundingClientRect().right - 10) item.clipped.push("result touches its border: " + el.textContent);
    });
      if (el instanceof HTMLElement && el.clientWidth > 1 && getComputedStyle(el).overflowX !== "visible"
        && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1)) item.clipped.push(`${el.tagName}.${el.className}`);
    });
    texts.forEach((a, i) => texts.slice(i + 1).forEach((b) => {
      if (a.el !== b.el && Math.min(a.r, b.r) - Math.max(a.l, b.l) > 2 && Math.min(a.b, b.b) - Math.max(a.y, b.y) > 2) item.overlap.push(`${a.t} / ${b.t}`);
    }));
    item.results = all(".demo-script .expect").map((el) => {
      const own = getComputedStyle(el), mark = getComputedStyle(el, "::before");
      return { ok: el.classList.contains("ok"), filled: !/^rgba\\(.*, 0\\)$/.test(own.backgroundColor), mark: mark.content === "none" ? "" : mark.clipPath,
        width: parseFloat(mark.width), color: own.borderTopColor, pin: getComputedStyle(el.parentElement.querySelector(".pin")).getPropertyValue("--pin"),
        contrast: [ratio(el), ratio(el.parentElement.querySelector(".pin"))] };
    });
    const panel = slide.querySelector(".block-panel"), evidence = slide.querySelector(".block-main > *");
    if (panel) {
      const title = document.createRange(), p = panel.getBoundingClientRect(), e = evidence.getBoundingClientRect(), tops = new Set();
      title.selectNodeContents(panel.querySelector(".title"));
      const boxes = [...title.getClientRects()].sort((a, b) => a.top - b.top); // a tilted title still gives one box per line
      item.lines = boxes.length;
      item.words = panel.querySelector(".title").textContent.trim().split(/\\s+/).length;
      item.panel = Math.max(...[...panel.children].map((el) => el.getBoundingClientRect().right)) - p.right;
      item.share = e.width * e.height / ((right - p.right) * (bottom - top));
    }
    const pre = slide.querySelector(".demo-cmd pre"), link = slide.querySelector(".demo-link");
    item.select = pre && getComputedStyle(pre).userSelect;
    item.href = link && link.href;
    out[slide.id] = item;
  });
  const pre = document.createElement("pre");
  pre.id = "report";
  pre.textContent = JSON.stringify(out);
  document.body.append(pre);
}, 50)));
</script>"""


def render(root, theme: str) -> dict:
    # Catalog order: evidence-frame comes last, so its shared .pin rules must not undo the ones of demo-script.
    demos = [build_catalog.component_parts(name, "")[3] for name in ("block-opener", "demo-script")]
    old = "".join(f'<section class="slide{" block-split" if "block" in name else ""}" id="{name}" data-dense>{body}</section>' for name, body in OLD.items())
    page = (SKILL / "shells/deck.html").read_text(encoding="utf-8")
    page = re.sub(r"themes/(?!deck-base)[\w-]+\.css", f"themes/{theme}.css", page)
    page = page.replace("</head>", styles("block-opener", "demo-script", "evidence-frame") + "</head>", 1)
    page = re.sub(r'<div id="stage">.*?<div id="notes"></div>', lambda _: f'<div id="stage">{"".join(demos)}{old}<div id="notes"></div>', page, count=1, flags=re.S)
    deck = root / "deck" / f"{theme}.html"
    deck.write_text(page.replace("</body>", REPORT + "</body>"), encoding="utf-8")
    proc = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--window-size=1920,1080", f"--user-data-dir={root / theme}",
                           "--virtual-time-budget=6000", "--dump-dom", deck.as_uri() + "?print"], text=True, capture_output=True, timeout=60)
    match = re.search(r'<pre id="report">(.*?)</pre>', proc.stdout, re.S)
    assert match, f"{theme}: no report ({BROWSER} exit {proc.returncode})\n{proc.stderr[-2000:]}"
    return json.loads(html.unescape(match[1]))


@pytest.fixture(scope="module")
def reports(tmp_path_factory):
    root = tmp_path_factory.mktemp("demo-block")
    for name in ("themes", "assets"):
        (root / name).symlink_to(SKILL / name, target_is_directory=True)
    (root / "deck").mkdir()
    themes = build_catalog.deck_themes()
    with ThreadPoolExecutor(4) as pool:
        return dict(zip(themes, pool.map(lambda theme: render(root, theme), themes)))


pytestmark = pytest.mark.skipif(not BROWSER, reason="needs a headless Chromium")
every_theme = pytest.mark.parametrize("theme", build_catalog.deck_themes())


@every_theme
def test_demo_reads_from_the_back_row(reports, theme):
    demo = reports[theme]["demo-en-vivo"]
    size = demo["size"]
    assert min(size["step"]) >= STEP, size
    assert min(size["result"]) >= max(RESULT, 1.6 * max(size["step"])), f"the expected status must dominate: {size}"
    assert demo["small"][0][0] >= SUPPORT, demo["small"]


@every_theme
def test_success_and_rejection_differ_by_more_than_color(reports, theme):
    for name in ("demo-en-vivo", "old-demo", "old-five"):
        results = reports[theme][name]["results"]
        yes, no = ([r for r in results if r["ok"] is ok] for ok in (True, False))
        assert yes and no
        assert all(r["filled"] for r in yes) and not any(r["filled"] for r in no), results
        assert all("polygon" in r["mark"] and r["width"] >= 30 for r in results), results
        assert not {r["mark"] for r in yes} & {r["mark"] for r in no}, results


@every_theme
def test_nothing_leaves_the_padding_overlaps_or_is_clipped(reports, theme):
    found = {f"{name} {key}": item[key] for name, item in reports[theme].items() for key in ("outside", "overlap", "clipped") if item[key]}
    assert not found


@every_theme
def test_block_evidence_owns_the_right_side(reports, theme):
    item = reports[theme]["bloque"]
    assert item["share"] >= EVIDENCE, f'{item["share"]:.2f} of the free right side'
    assert item["small"][0][0] >= SUPPORT, item["small"]


@every_theme
def test_block_titles_do_not_stack_single_words(reports, theme):
    for name in ("bloque", "old-block"):
        item = reports[theme][name]
        assert item["lines"] <= (item["words"] + 1) // 2, f'{name}: {item["words"]} words in {item["lines"]} lines'
        assert item["panel"] <= 0, f"{name}: the header leaves the color panel"


@every_theme
def test_older_markup_stays_legible(reports, theme):
    for name, (step, text) in OLD_SIZES.items():
        item = reports[theme][name]
        assert min(item["size"]["step"]) >= step, (name, item["size"])
        assert item["small"][0][0] >= text, (name, item["small"])


@every_theme
def test_command_link_and_categories_keep_working(reports, theme):
    report = reports[theme]
    for name in ("demo-en-vivo", "old-demo"):
        assert report[name]["select"] == "all" and report[name]["href"] == "http://127.0.0.1:8000/docs/"
    for part in ("color", "pin"):
        assert len({r[part] for r in report["old-kinds"]["results"]}) == 3, f"k1, k2 and k3 paint the same {part}"
    contrast = [r["contrast"] for r in report["old-kinds"]["results"]]
    assert min(min(pair) for pair in contrast) >= 3, f"filled result and pin of k1, k2, k3: {contrast}"

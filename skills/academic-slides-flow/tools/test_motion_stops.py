"""Motion on a slide ends by itself: nothing keeps moving next to the speaker. Only the character stays alive
(a slow breath and a blink)."""
import json
import re
import subprocess

import pytest

import build_catalog
from test_fit import BROWSER, SKILL

ALIVE = {"mascot-breathe", "mascot-blink"}
OLD = """<section class="slide deck-case-map" id="old-case"><h1 class="title sm">Caso</h1><div class="case-map"><div class="case-node"><strong>Uno</strong></div>
<div class="case-link">une</div><div class="case-node"><strong>Dos</strong></div></div></section>
<section class="slide" id="old-evidence"><figure class="browser-frame">
<div class="shot"><b class="pin abs">1</b></div></figure></section>"""
REPORT = """<script>
addEventListener("load", () => document.fonts.ready.then(() => setTimeout(() => {
  const loops = [], seen = new Set();
  document.querySelectorAll(".slide").forEach((slide, i) => {
    show(i);
    slide.getBoundingClientRect();
    document.getAnimations().forEach((a) => {
      seen.add(a.animationName);
      if (a.effect.getComputedTiming().iterations === Infinity) loops.push(slide.id + " " + a.animationName);
    });
  });
  const pre = document.createElement("pre");
  pre.id = "report";
  pre.textContent = JSON.stringify({ loops, seen: [...seen] });
  document.body.append(pre);
}, 50)));
</script>"""


@pytest.mark.skipif(not BROWSER, reason="needs a headless Chromium")
def test_only_the_character_keeps_moving(tmp_path):
    (tmp_path / "assets").symlink_to(SKILL / "assets", target_is_directory=True)
    (tmp_path / "themes").symlink_to(SKILL / "themes", target_is_directory=True)
    build_catalog.main(["--out", str(tmp_path / "catalog")])
    page = tmp_path / "catalog/deportivo.html"
    page.write_text(page.read_text(encoding="utf-8").replace('<div id="notes"></div>', OLD + '<div id="notes"></div>', 1).replace("</body>", REPORT + "</body>"), encoding="utf-8")
    proc = subprocess.run([BROWSER, "--headless=new", "--disable-gpu", "--window-size=1920,1080", "--virtual-time-budget=6000",
                           "--dump-dom", page.as_uri()], text=True, capture_output=True, timeout=60)
    match = re.search(r'<pre id="report">(.*?)</pre>', proc.stdout, re.S)
    assert match, proc.stderr[-2000:]
    report = json.loads(match[1])
    assert {"anim-pulse", "anim-arrow", "anim-spin", "mascot-breathe"} <= set(report["seen"]), "the animations did not run"
    assert [loop for loop in report["loops"] if loop.split()[1] not in ALIVE] == []

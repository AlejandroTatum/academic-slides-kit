"""The signature is opt-in: decks assembled from the shell carry Pingo only with data-signature="pingo" on <html>."""
import json
import re
import subprocess

import pytest

from test_fit import BROWSER, SKILL


def signed(shell: str) -> str:
    """The shell as a deck that asks for the signature."""
    html = shell.replace('<html ', '<html data-signature="pingo" ', 1)
    assert html != shell
    return html


SLIDES = """
<section class="slide active">
  <h1 class="title">Título</h1><p>Contenido</p>
  <div class="foot"><span>Materia</span><span class="page">01</span></div>
</section>
<section class="slide split rev">
  <h2 class="title">Pregunta</h2><div><svg><use href="#m-capi-ask"/></svg></div>
</section>
<section class="slide"><div><svg><use href="#m-pingo-point"/></svg></div></section>
"""

REPORT = """
<script>
addEventListener('load', () => document.fonts.ready.then(() => {
  const report = [...document.querySelectorAll('.slide')].map(slide => {
    const marks = slide.querySelectorAll('.pingo-signature');
    if (marks.length !== 1) return marks.length;
    const mark = marks[0], style = getComputedStyle(mark);
    const r = slide.getBoundingClientRect(), b = mark.getBoundingClientRect();
    const scale = r.height / 1080;
    const clear = [...slide.querySelectorAll('.title, .foot, .fit')].every(el => {
      const box = el.getBoundingClientRect();
      return box.right <= b.left || box.top >= b.bottom || box.bottom <= b.top;
    });
    return {
      width: b.width / scale, height: b.height / scale,
      right: (r.right - b.right) / scale, top: (b.top - r.top) / scale,
      clear, fitted: !!slide.querySelector(':scope > .fit'),
      decorative: mark.getAttribute('aria-hidden') === 'true' && style.pointerEvents === 'none',
      standalone: !!mark.querySelector('path') && !mark.querySelector('use, image'),
      visible: style.visibility === 'visible' && style.opacity === '1' && !mark.closest('.fit')
    };
  });
  const pre = document.createElement('pre');
  pre.id = 'signature-report';
  pre.textContent = JSON.stringify(report);
  document.body.append(pre);
}));
</script>
"""


@pytest.mark.skipif(not BROWSER, reason="needs a headless Chromium")
@pytest.mark.parametrize('theme', ['deportivo', 'retro'])
@pytest.mark.parametrize('query', ['', '?print'])
def test_signature_in_assembled_deck(tmp_path, theme, query):
    for name in ('themes', 'assets'):
        (tmp_path / name).symlink_to(SKILL / name, target_is_directory=True)
    shell = signed((SKILL / 'shells/deck.html').read_text()).replace('deportivo.css', theme + '.css')
    slides = SLIDES
    for name in ('editorial-cover', 'visual-close'):
        component = (SKILL / f'components/{name}.html').read_text()
        shell = shell.replace('</head>', re.search(r'<style>.*?</style>', component, re.S)[0] + '</head>')
        slides += re.search(r'<section .*?</section>', component, re.S)[0]
    html = re.sub(r'<section .*?</section>', lambda _: slides, shell, count=1, flags=re.S)
    page = tmp_path / 'deck/index.html'
    page.parent.mkdir()
    page.write_text(html.replace('</body>', REPORT + '</body>'))
    proc = subprocess.run([BROWSER, '--headless=new', '--disable-gpu', '--window-size=1920,1080',
                           '--virtual-time-budget=6000', '--dump-dom', page.as_uri() + query],
                          text=True, capture_output=True, timeout=60)
    result = re.search(r'<pre id="signature-report">(.*?)</pre>', proc.stdout)
    assert proc.returncode == 0 and result, proc.stderr[-2000:]
    plain, capi, pingo, cover, close = json.loads(result[1])
    assert pingo == 0
    for mark in (plain, capi, cover, close):
        assert isinstance(mark, dict), f'expected one signature, found {mark}'
        assert mark['decorative'] and mark['standalone'] and mark['visible']
        assert mark['clear'] and 0 <= mark['top'] <= 40 and mark['right'] >= 0
        assert 90 <= mark['width'] <= 150 and 90 <= mark['height'] <= 160
        if theme == 'retro' and mark is not cover:
            assert mark['width'] + mark['right'] <= 120  # outside the window frame
    assert plain['fitted'] and capi['fitted']
    assert min(cover['width'], close['width']) > plain['width']


UNSIGNED = """
<script>
addEventListener('load', () => document.fonts.ready.then(() => {
  const pre = document.createElement('pre');
  pre.id = 'signature-report';
  pre.textContent = JSON.stringify({
    portraits: document.querySelectorAll('.pingo-signature').length,
    drawings: document.querySelectorAll('#stage svg').length,
    styles: [...document.querySelectorAll('style')].filter(el => el.textContent.includes('pingo')).length
  });
  document.body.append(pre);
}));
</script>
"""


@pytest.mark.skipif(not BROWSER, reason="needs a headless Chromium")
@pytest.mark.parametrize('query', ['', '?print'])
def test_shell_without_the_attribute_adds_no_portrait_and_no_style(tmp_path, query):
    for name in ('themes', 'assets'):
        (tmp_path / name).symlink_to(SKILL / name, target_is_directory=True)
    shell = (SKILL / 'shells/deck.html').read_text()
    html = re.sub(r'<section .*?</section>', lambda _: SLIDES, shell, count=1, flags=re.S)
    page = tmp_path / 'deck/index.html'
    page.parent.mkdir()
    page.write_text(html.replace('</body>', UNSIGNED + '</body>'))
    proc = subprocess.run([BROWSER, '--headless=new', '--disable-gpu', '--window-size=1920,1080',
                           '--virtual-time-budget=6000', '--dump-dom', page.as_uri() + query],
                          text=True, capture_output=True, timeout=60)
    result = re.search(r'<pre id="signature-report">(.*?)</pre>', proc.stdout)
    assert proc.returncode == 0 and result, proc.stderr[-2000:]
    # The two drawings are the ones written in SLIDES.
    assert json.loads(result[1]) == {'portraits': 0, 'drawings': 2, 'styles': 0}


FIGURE_AND_BUBBLE = """
<script>
addEventListener('load', () => document.fonts.ready.then(() => {
  document.querySelectorAll('.slide').forEach(slide => slide.classList.add('active'));
  const beak = getComputedStyle(document.querySelector('.figure-full .pingo-signature path[fill="#FFA338"]'));
  const {strokeWidth: stroke, strokeDasharray: dash, animationName: animation} = beak;
  document.getAnimations().forEach(a => a.cancel());  // measure the settled bubble
  const title = document.querySelector('#mascota .title').getBoundingClientRect();
  const bubble = document.querySelector('#mascota .mascot-say').getBoundingClientRect();
  const pre = document.createElement('pre');
  pre.id = 'signature-report';
  pre.textContent = JSON.stringify({
    stroke, dash, animation, gap: bubble.top - title.bottom
  });
  document.body.append(pre);
}));
</script>
"""


@pytest.mark.skipif(not BROWSER, reason="needs a headless Chromium")
@pytest.mark.parametrize('theme', sorted(p.stem for p in (SKILL / 'catalog').glob('*.html') if p.stem != 'index'))
def test_pingo_keeps_his_drawing_and_bubble_clear_in_every_theme(tmp_path, theme):
    for name in ('themes', 'assets'):
        (tmp_path / name).symlink_to(SKILL / name, target_is_directory=True)
    shell = signed((SKILL / 'shells/deck.html').read_text()).replace('deportivo.css', theme + '.css')
    slides = ''
    for name in ('figure-full', 'mascot'):
        component = (SKILL / f'components/{name}.html').read_text()
        shell = shell.replace('</head>', re.search(r'<style>.*?</style>', component, re.S)[0] + '</head>')
        slides += re.search(r'<section .*?</section>', component, re.S)[0]
    html = re.sub(r'<section .*?</section>', lambda _: slides, shell, count=1, flags=re.S)
    page = tmp_path / 'deck/index.html'
    page.parent.mkdir()
    page.write_text(html.replace('</body>', FIGURE_AND_BUBBLE + '</body>'))
    proc = subprocess.run([BROWSER, '--headless=new', '--disable-gpu', '--window-size=1920,1080',
                           '--virtual-time-budget=6000', '--dump-dom', page.as_uri()],
                          text=True, capture_output=True, timeout=60)
    result = re.search(r'<pre id="signature-report">(.*?)</pre>', proc.stdout)
    assert proc.returncode == 0 and result, proc.stderr[-2000:]
    report = json.loads(result[1])
    assert (report['stroke'], report['dash'], report['animation']) == ('2.5px', 'none', 'none')
    assert report['gap'] >= 12

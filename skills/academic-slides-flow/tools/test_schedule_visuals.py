"""Read CPU ownership from the actual widths and labels in each drawing."""
from pathlib import Path
from xml.etree import ElementTree as ET

COMPONENTS = Path(__file__).parents[1] / 'components'


def drawing(name):
    html = (COMPONENTS / f'{name}.html').read_text(encoding='utf-8')
    assert 'deck' in html.splitlines()[0]
    return ET.fromstring(html[html.index('<svg'):html.index('</svg>') + 6])


def schedule(row, origin, step):
    slots = ''
    for block in row.findall('g'):
        bar = block.find('rect')
        label = block.find('text')
        x, width = int(bar.get('x')), int(bar.get('width'))
        assert x == origin + len(slots) * step
        assert width % step == 0
        assert int(label.get('x')) == x + width / 2
        assert f'var(--a{"ABC".index(label.text) + 1})' in bar.get('fill')
        slots += label.text * (width // step)
    return slots


def test_fcfs_wait_extends_from_arrival_to_c():
    svg = drawing('illustrated-timeline')
    ticks = {t.text: int(t.get('x')) for t in svg.findall('.//g[@class="ticks"]/text')}
    step = (ticks['10'] - ticks['0']) // 10
    assert schedule(svg.find('g[@class="fcfs"]'), ticks['0'], step) == 'AAAAAABBCC'
    wait = svg.find('.//line[@class="wait"]')
    assert int(wait.get('x1')) == ticks['0']
    assert int(wait.get('x2')) == ticks['8'] == ticks['0'] + 8 * step


def test_shared_scale_and_direct_start_labels():
    svg = drawing('schedule-compare')
    ticks = svg.findall('.//g[@class="ticks"]/text')
    origin = int(ticks[0].get('x'))
    step = (int(ticks[-1].get('x')) - origin) // 10
    assert [(int(t.text), int(t.get('x'))) for t in ticks] == [
        (ms, origin + step * ms) for ms in range(0, 11, 2)]
    for policy, slots in [('fcfs', 'AAAAAABBCC'), ('rr', 'AABBCCAAAA')]:
        row = svg.find(f'g[@class="{policy}"]')
        assert schedule(row, origin, step) == slots
        start = slots.index('C')
        label = svg.find(f'.//text[.="C empieza a los {start} ms"]')
        assert int(label.get('x')) == origin + start * step

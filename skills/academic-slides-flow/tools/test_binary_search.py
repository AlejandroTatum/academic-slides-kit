"""Check the worked search and its presenter controls."""

import xml.etree.ElementTree as ET
from pathlib import Path


SOURCE = Path(__file__).parents[1] / 'components/binary-search.html'


def test_each_probe_keeps_only_the_possible_half():
    source = SOURCE.read_text()
    slide = ET.fromstring(source[source.index('<section'):])
    rows = slide.findall('.//ol/li')
    assert len(rows) == 3
    target = 48
    for i, row in enumerate(rows):
        cells = row.findall('div/span')
        values = [int(cell.text) for cell in cells]
        if i == 0:
            assert values == sorted(set(values))
            original = values
        else:
            assert values == remaining
        middle = len(values) // 2
        probe = values[middle]
        assert cells[middle].get('class') == 'probe'
        sign = '<' if probe < target else '>' if probe > target else '='
        assert row.findtext('p/b') == f'{probe} {sign} {target}'
        remaining = [v for v in values if (v - probe) * (target - probe) > 0]
        assert [int(c.text) for c in cells if c.get('class') == 'kept'] == remaining
        assert [int(c.text) for c in cells if c.get('class') == 'cut'] == [
            v for v in values if v != probe and v not in remaining
        ]
    assert probe == target
    assert f'Posición {original.index(target) + 1}' in ''.join(rows[-1].itertext())


def test_focus_motion_is_only_for_the_live_deck():
    source = SOURCE.read_text()
    slide = ET.fromstring(source[source.index('<section'):])
    assert all(row.get('tabindex') == '0' for row in slide.findall('.//ol/li'))
    static, motion = source.split('@media screen and (prefers-reduced-motion: no-preference)')
    assert 'animation:' not in static
    assert ':focus-visible' in static
    assert 'body:not(.print) .slide.active .binary-search li:focus' in motion
    assert 'animation:' in motion

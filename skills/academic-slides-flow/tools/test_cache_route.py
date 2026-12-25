"""The moving packet must follow the same directed routes readers see on paper."""
from pathlib import Path
from xml.etree import ElementTree as ET


COMPONENT = Path(__file__).parents[1] / 'components' / 'cache-route.html'


def test_static_diagram_explains_both_outcomes_offline():
    html = COMPONENT.read_text(encoding='utf-8')
    assert html.startswith('<!-- component: cache-route | deck, every theme')
    slide = ET.fromstring(html[html.index('<section'):])
    assert 'evita consultar' in slide.findtext('h1')
    labels = {node.text for node in slide.iter('text')}
    assert {'Cliente', 'Caché', 'Base de datos', 'Acierto', 'Fallo'} <= labels
    assert 'https:' not in html and '<script' not in html


def test_only_a_miss_visits_the_database_before_replying():
    html = COMPONENT.read_text(encoding='utf-8')
    slide = ET.fromstring(html[html.index('<section'):])
    tracks = {f"#{p.get('id')}" for p in slide.findall('.//path[@pathLength]')}
    for outcome, expected in [('hit', ['request', 'reply']),
                              ('miss', ['request', 'lookup', 'data', 'reply'])]:
        packet = slide.find(f".//g[@data-route='{outcome}']")
        sequence = [leg.get('href') for leg in packet.findall('use')]
        assert sequence == [f'#cache-{leg}' for leg in expected]
        assert tracks.issuperset(sequence)
    assert '@media screen and (prefers-reduced-motion: no-preference)' in html
    assert 'body:not(.print) .slide.active' in html

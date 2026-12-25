from pathlib import Path
from xml.etree import ElementTree as ET


COMPONENT = Path(__file__).parents[1] / 'components' / 'ready-queue.html'


def test_printed_queue_before_second_dispatch():
    html = COMPONENT.read_text(encoding='utf-8')
    svg = ET.fromstring(html[html.index('<svg'):html.index('</svg>') + 6])
    # Read the illustrated processes from head to tail, not the speaker notes.
    processes = svg.findall('.//g[@class="rq-process"]')
    positions = sorted(processes, key=lambda g: int(g.get('transform').split('(')[1].split()[0]))
    assert [[t.text for t in g.iter('text') if t.get('class') != 'rq-initial-time']
            for g in positions] == [
        ['B', '2 ms'], ['C', '2 ms'], ['A', '4 ms'],
    ]
    # One visible arc per 2 ms, independent of the reusable reel's paint in PDF.
    for process in positions:
        final_time = next(t.text for t in process.iter('text') if t.text.endswith(' ms') and t.get('class') != 'rq-initial-time')
        arcs = process.findall('.//path[@class="rq-work"]')
        initial = process.findall('.//g[@class="rq-before"]/path[@class="rq-work"]')
        assert 2 * (len(arcs) - len(initial)) == int(final_time.split()[0])
    labels = [t.text for t in svg.iter('text')]
    assert {'CPU', 'Frente', 'Final', 'A usó 2 de sus 6 ms'} <= set(labels)

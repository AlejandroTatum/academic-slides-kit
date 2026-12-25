"""Check the static figures that survive print and reduced motion."""

from pathlib import Path
from xml.etree import ElementTree


COMPONENTS = Path(__file__).parent.parent / 'components'
FCFS = (0, 6, 8)
RR = (4, 2, 4)


def figure(name):
    html = (COMPONENTS / f'{name}.html').read_text(encoding='utf-8')
    return ElementTree.fromstring(html[html.index('<svg'):html.index('</svg>') + 6])


def test_dumbbell_labels_and_positions_share_one_linear_scale():
    chart = figure('chart-dumbbell')
    ticks = {int(t.text): int(t.get('x')) for t in chart.findall("g[@class='ticks']/text")}
    step = (ticks[8] - ticks[0]) / 8
    assert step > 0
    assert ticks == {v: ticks[0] + step * v for v in range(0, 9, 2)}
    for job, before, after in zip('ABC', FCFS, RR):
        row = chart.find(f"g[@aria-label='{job}']")
        assert row.find('text').text == job
        line = row.find('line')
        for end, (policy, wait) in enumerate([('FCFS', before), ('RR', after)], 1):
            dot = row.find(f"circle[@class='{policy}']")
            label = row.find(f"text[.='{policy} {wait}']")
            assert int(dot.get('cx')) == ticks[wait]
            assert label.get('x') == line.get(f'x{end}') == dot.get('cx')
        assert row.findall('text')[-1].text == f'{after - before:+d}'.replace('-', '−')


def test_mean_uses_every_wait_in_job_order_and_rounds_only_at_the_end():
    math = figure('math-transform')
    for policy, waits in [('RR', RR), ('FCFS', FCFS)]:
        row = math.find(f"g[@aria-label='{policy}']")
        mean = f'{sum(waits) / len(waits):.2f}'.replace('.', ',')
        assert [t.text for t in row.iter('text')] == [
            policy, str(waits[0]), '+', str(waits[1]), '+', str(waits[2]),
            '3', '=', str(sum(waits)), '3', '≈', mean, 'ms',
        ]

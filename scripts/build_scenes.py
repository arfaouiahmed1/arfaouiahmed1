"""Build the README's animated ASCII graphics, each in a wide and a phone layout.

Usage: pip install opencv-python-headless numpy && python scripts/build_scenes.py
All text lives here; repository languages and stars come from docs/github-stats.json.
"""
import json
import math
import random
import textwrap
from html import escape

from portrait import ROOT, ascii_portrait

# One background, two text greys, one accent and one secondary colour.
BG, LINE, FG, MUTED, GREEN, BLUE = '#0d1117', '#30363d', '#e6edf3', '#8b949e', '#3fb950', '#79c0ff'
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
FRAMES = 16
STYLE = '''
.f{opacity:0;animation:frame 8s steps(1) infinite}
.type{animation:type 14s ease-out infinite both}
.hop{opacity:0;animation:hop 3s linear infinite}
.grow{animation:grow 7s ease-out infinite both;transform-box:fill-box;transform-origin:left}
.cursor{animation:blink 1.1s steps(1) infinite}
@keyframes frame{0%{opacity:1}6.25%{opacity:0}}
@keyframes type{0%{opacity:0}3%,94%{opacity:1}100%{opacity:0}}
@keyframes hop{0%{opacity:1;transform:translate(0,0)}20%{opacity:1;transform:translate(var(--x),var(--y))}21%,100%{opacity:0}}
@keyframes grow{0%{transform:scaleX(0)}30%,100%{transform:scaleX(1)}}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){.f,.type,.hop,.grow,.cursor{animation:none}.f0{opacity:1}}
'''


def text(x, y, value, fill=FG, size=16, extra=''):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" xml:space="preserve" {extra}>{escape(value)}</text>'


def mono(x, y, value, fill=FG, size=15, extra=''):
    """Fixed character width, so ASCII boxes and bars line up in any monospace font."""
    width = round(len(value) * size * .6, 1)
    return text(x, y, value, fill, size, f'textLength="{width}" lengthAdjust="spacingAndGlyphs" {extra}')


def svg(width, height, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'role="img" aria-label="{escape(label)}" font-family="{FONT}"><style>{STYLE}</style>'
            f'<rect width="{width}" height="{height}" rx="8" fill="{BG}"/>\n{"".join(body)}\n</svg>\n')


def heading(width, title):
    columns = int((width - 48) / 9)
    return mono(24, 34, f'-- {title} '.ljust(columns, '-'), GREEN)


def typed(index, content, step=.12):
    return f'<g class="type" style="animation-delay:{index * step:.2f}s">{content}</g>'


def hero(narrow):
    width, height = (520, 990) if narrow else (1200, 650)
    dots = ''.join(f'<circle cx="{24 + i * 20}" cy="22" r="6" fill="{c}"/>' for i, c in enumerate(('#ff5f57', '#febc2e', '#28c840')))
    body = [dots, f'<path d="M0 44H{width}" stroke="{LINE}"/>']
    size, step, left = (9.5, 10.4, 21) if narrow else (10.6, 11.4, 24)
    for i, row in enumerate(ascii_portrait()):
        body.append(typed(i, mono(left, 74 + i * step, row, FG, size), .04))
    info = [('name', 'Ahmed Arfaoui'), ('role', 'AI / ML Engineer'), ('based', 'Tunis, Tunisia'),
            ('focus', 'agents, retrieval, forecasting'), ('code', 'Python, TypeScript, Java'),
            ('ml', 'PyTorch, scikit-learn, LightGBM'), ('agents', 'LangGraph, LangChain, Playwright'),
            ('backend', 'FastAPI, Django, PostgreSQL'), ('ops', 'Docker, Azure, Grafana'),
            ('status', 'looking for AI/ML engineering work')]
    x, y = (24, 634) if narrow else (580, 128)
    body.append(typed(1, text(x, y, 'ahmed@github:~$ whoami', GREEN, 17)))
    for i, (key, value) in enumerate(info):
        row = y + 34 + i * 30
        body.append(typed(i + 2, text(x, row, key, BLUE) + text(x + 100, row, value)))
    end = y + 34 + len(info) * 30 + 10
    body.append(text(x, end, '$', GREEN) + f'<rect class="cursor" x="{x + 20}" y="{end - 14}" width="9" height="17" fill="{FG}"/>')
    label = 'ASCII portrait of Ahmed Arfaoui beside a list of role, location, focus and tools.'
    return svg(width, height, body, label)


def galaxy(narrow, data):
    rng = random.Random(7)
    width, height = (520, 650) if narrow else (1200, 600)
    cx, cy = width / 2, 330 if narrow else 320
    reach, squash = (235, 1.15) if narrow else (480, .46)
    stars = []
    for arm in (0, math.pi):
        for _ in range(450 if narrow else 850):
            t = rng.random()
            stars.append((t, arm + t * 3.6 + rng.gauss(0, .2), rng.gauss(0, 7), rng.gauss(0, 6),
                          rng.choice('@#*+' if t < .15 else '*+:..' if t < .55 else ':....')))
    body = [heading(width, 'projects')]
    # Two identical arms, so turning half a circle loops seamlessly.
    for frame in range(FRAMES):
        turn = frame * math.pi / FRAMES
        layers = {}
        for t, angle, jx, jy, glyph in stars:
            radius = 24 + reach * t
            x = cx + radius * math.cos(angle + turn) + jx
            y = cy + radius * math.sin(angle + turn) * squash + jy
            if 16 < x < width - 16 and 56 < y < height - 10:
                colour = GREEN if t < .12 else BLUE if t < .5 else MUTED
                layers.setdefault((round(y / 15), colour), {})[round(x / 8.4)] = glyph
        rows = []
        for (row, colour), cells in sorted(layers.items()):
            first = min(cells)
            line = ''.join(cells.get(i, ' ') for i in range(first, max(cells) + 1))
            rows.append(mono(round(first * 8.4, 1), row * 15, line, colour, 14))
        body.append(f'<g class="f{"" if frame else " f0"}" style="animation-delay:{frame * .5 - FRAMES * .5:.1f}s">{"".join(rows)}</g>')

    repos = {r['name']: r for r in data['repos']}
    if narrow:
        spots = [(135, 205), (385, 205), (135, 455), (385, 455), (135, 110), (385, 110), (135, 550), (385, 550), (260, 615)]
    else:
        spots = [(430, 245), (765, 260), (470, 420), (755, 405), (190, 170), (990, 160), (215, 505), (955, 505), (600, 100)]
    names = [('Open-Web-Catcher', 'open-web-catcher'), ('PitWall-ML', 'pitwall-ml'), ('huntflow', 'huntflow'),
             ('signalrank', 'signalrank'), ('Data-Farmers-FarmWise-4DS3', 'farmwise'), ('NewBot-AI', 'newsbot-ai'),
             ('pursivo', 'pursivo'), ('RepForge', 'repforge'), ('awcc-controls', 'awcc-controls')]
    for (name, label), (x, y) in zip(names, spots):
        repo = repos.get(name)
        note = repo['language'] if repo else 'Python / TypeScript'
        box = max(len(label) + 4, len(note)) * 9.6 + 20
        body.append(f'<rect x="{x - box / 2}" y="{y - 14}" width="{box}" height="48" rx="6" fill="{BG}" stroke="{LINE}"/>')
        body.append(text(x, y + 6, f'* {label}', FG, 16, 'text-anchor="middle" font-weight="bold"'))
        body.append(text(x, y + 26, note, MUTED, 13, 'text-anchor="middle"'))
    body.append(f'<rect x="{cx - 52}" y="{cy - 16}" width="104" height="30" rx="6" fill="{BG}"/>')
    body.append(text(cx, cy + 5, '( me )', GREEN, 18, 'text-anchor="middle" font-weight="bold"'))
    return svg(width, height, body, 'Projects as labelled stars in a rotating spiral galaxy made of text characters.')


PIPELINES = [
    ('open-web-catcher', ['console', 'fastapi', 'langgraph', 'specialists', 'browser', 'evidence']),
    ('pitwall-ml', ['race data', 'polars', 'lightgbm', 'conformal', 'simulator', 'dashboard']),
    ('huntflow', ['job sources', 'dedupe', 'retrieval', 'langgraph', 'my approval', 'resume run']),
    ('signalrank', ['cv', 'bm25 + vector', 'rank fusion', 'rerank (opt.)', 'ranking', 'metrics']),
]


def pipelines(narrow):
    width, height = (520, 930) if narrow else (1200, 505)
    body = [heading(width, 'how data moves')]

    def box(x, y, stage):
        return (mono(x, y, '+---------------+', MUTED) + mono(x, y + 17, '|' + stage.center(15) + '|')
                + mono(x, y + 34, '+---------------+', MUTED))

    def packet(x, y, dx, dy, delay):
        return (f'<g class="hop" style="--x:{dx}px;--y:{dy}px;animation-delay:{delay:.1f}s">'
                f'{mono(x, y, "o", GREEN, 18)}</g>')

    for number, (name, stages) in enumerate(PIPELINES):
        if narrow:
            x, top = 60 + (number % 2) * 255, 70 + (number // 2) * 430
            body.append(text(x + 76, top, name, BLUE, 16, 'text-anchor="middle" font-weight="bold"'))
            for i, stage in enumerate(stages):
                y = top + 24 + i * 66
                body.append(box(x, y, stage))
                if i < len(stages) - 1:
                    body.append(text(x + 76, y + 54, 'v', BLUE, 15, 'text-anchor="middle"'))
                    body.append(packet(x + 96, y + 46, 0, 12, i * .6 + number * .2))
        else:
            y = 80 + number * 108
            body.append(mono(24, y, name, BLUE, extra='font-weight="bold"'))
            for i, stage in enumerate(stages):
                x = 24 + i * 199
                body.append(box(x, y + 22, stage))
                if i < len(stages) - 1:
                    body.append(mono(x + 156, y + 39, '---->', BLUE))
                    body.append(packet(x + 156, y + 36, 32, 0, i * .6 + number * .2))
    return svg(width, height, body, 'Stages of Open Web Catcher, PitWall ML, HuntFlow and SignalRank, with data moving between them.')


def calibration(narrow):
    width, height = (520, 280) if narrow else (1200, 270)
    cells = 34 if narrow else 80
    body = [heading(width, 'pitwall-ml calibration, 3931 test laps')]
    groups = [('coverage of the nominal 80% interval', 100, [('raw', 58.4, '58.4%'), ('calibrated', 78.6, '78.6%')]),
              ('mean interval width', 3, [('raw', 1.20, '1.20 s'), ('calibrated', 2.26, '2.26 s')])]
    y = 74
    for title, top, bars in groups:
        body.append(text(24, y, title, BLUE))
        for label, value, shown in bars:
            y += 30
            x = 135
            body.append(mono(24, y, label, FG) + mono(x, y, '.' * cells, LINE))
            body.append(f'<g class="grow">{mono(x, y, "#" * round(value / top * cells), GREEN if label == "calibrated" else MUTED)}</g>')
            body.append(mono(x + cells * 9 + 14, y, shown))
        y += 48
    return svg(width, height, body,
               'Coverage rises from 58.4% to 78.6% while mean interval width grows from 1.20 to 2.26 seconds.')


CAREER = [
    ('now', '2026', 'looking for AI/ML engineering work'),
    ('soft-stars', 'Dec 2025 - Jun 2026', 'agentic systems intern, built Open Web Catcher'),
    ('vermeg', 'Aug - Sep 2025', 'data science intern, XML configs to Java'),
    ('esprit-lab', 'Jun - Aug 2025', 'data science intern, FastAPI, RAG, clustering'),
    ('cmr-tunisie', 'Jul - Aug 2024', 'BI intern, sales forecasting'),
    ('esprit', '2022 - 2026', 'software engineering, data science and AI, Mention Excellent'),
    ('ipeib', '2019 - 2022', 'maths and physics prep, then changed direction'),
]


def career(narrow):
    width = 520 if narrow else 1200
    body = [heading(width, 'path so far')]
    y = 72
    for i, (ref, when, message) in enumerate(CAREER):
        colour = GREEN if ref == 'now' else BLUE
        entry = mono(24, y, '*', GREEN) + mono(44, y, ref, colour, extra='font-weight="bold"')
        if narrow:
            lines = textwrap.wrap(message, 49)
            entry += mono(170, y, when, MUTED)
            entry += ''.join(mono(44, y + 22 + n * 20, line) for n, line in enumerate(lines))
            used = 34 + len(lines) * 20
        else:
            entry += mono(190, y, when, MUTED) + mono(400, y, message)
            used = 40
        if i < len(CAREER) - 1:
            entry += ''.join(mono(24, y + step, '|', MUTED) for step in range(20, used, 20))
        body.append(typed(len(CAREER) - i, entry, .45))
        y += used
    return svg(width, y + 4, body, 'Career from IPEIB and ESPRIT through four internships to looking for work.')


def main():
    data = json.loads((ROOT / 'docs/github-stats.json').read_text())
    scenes = {'hero': hero, 'galaxy': lambda narrow: galaxy(narrow, data), 'pipelines': pipelines,
              'calibration': calibration, 'career': career}
    for name, build in scenes.items():
        (ROOT / f'assets/{name}.svg').write_text(build(False))
        (ROOT / f'assets/{name}-narrow.svg').write_text(build(True))


if __name__ == '__main__':
    main()

"""Build the README's animated ASCII graphics, each in a wide and a phone layout.

Usage: pip install opencv-python-headless numpy pyfiglet && python scripts/build_scenes.py
All text lives here; repository languages and stars come from scripts/github-stats.json.
"""
import json
import math
import random
from html import escape

import pyfiglet

from portrait import ROOT, ascii_portrait

# One background, two text greys, one accent and one secondary colour.
BG, LINE, FG, MUTED, GREEN, BLUE = '#0d1117', '#30363d', '#e6edf3', '#8b949e', '#3fb950', '#79c0ff'
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
FRAMES = 16
STYLE = '''
.f{opacity:0;animation:frame 8s steps(1) infinite}
.type{animation:type 14s ease-out infinite both}
.cursor{animation:blink 1.1s steps(1) infinite}
@keyframes frame{0%{opacity:1}6.25%{opacity:0}}
@keyframes type{0%{opacity:0}3%,94%{opacity:1}100%{opacity:0}}
@keyframes blink{50%{opacity:0}}
'''
# Last in the stylesheet, so it wins over every scene's animation.
STILL = '@media (prefers-reduced-motion:reduce){*{animation:none!important}.f0,.g3{opacity:1}}'


def text(x, y, value, fill=FG, size=16, extra=''):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" xml:space="preserve" {extra}>{escape(value)}</text>'


def mono(x, y, value, fill=FG, size=15, extra=''):
    """Fixed character width, so ASCII boxes and bars line up in any monospace font."""
    width = round(len(value) * size * .6, 1)
    return text(x, y, value, fill, size, f'textLength="{width}" lengthAdjust="spacingAndGlyphs" {extra}')


def svg(width, height, body, label, css=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'role="img" aria-label="{escape(label)}" font-family="{FONT}"><style>{STYLE}{css}{STILL}</style>'
            f'<rect width="{width}" height="{height}" rx="8" fill="{BG}"/>\n{"".join(body)}\n</svg>\n')


def figlet(x, y, word, size, fill=GREEN, font='standard'):
    rows = pyfiglet.figlet_format(word, font=font, width=300).rstrip().split('\n')
    return ''.join(mono(x, round(y + i * size * 1.1, 1), row, fill, size) for i, row in enumerate(rows) if row.strip())


def typed(index, content, step=.12):
    return f'<g class="type" style="animation-delay:{index * step:.2f}s">{content}</g>'


def hero(narrow):
    width, height = (520, 1220) if narrow else (1200, 650)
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
    if narrow:
        body.append(typed(0, figlet(24, 632, 'AHMED', 14) + figlet(24, 724, 'ARFAOUI', 14)))
    else:
        body.append(typed(0, figlet(580, 84, 'AHMED ARFAOUI', 12.5)))
    x, y = (24, 838) if narrow else (580, 208)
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
    body = [figlet(24, 26, 'projects', 11, font='small')]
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

    # Keep the stars from running through the title, which is drawn again on top.
    body.append(f'<rect x="12" y="12" width="210" height="68" fill="{BG}"/>' + figlet(24, 26, 'projects', 11, font='small'))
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


def art(rows, x=0, y=0, fill=MUTED, extra=''):
    return ''.join(mono(x, y + i * 17, row, fill, 15, extra) for i, row in enumerate(rows) if row.strip())


def move(cls, content, style=''):
    return f'<g class="{cls}" style="{style}">{content}</g>'


# Each artwork draws into a 324 x 140 box and returns (svg, css).
def spider():
    web = [r"  \      |      /", r"   \ .---+---. /", r"    X    |    X", r"---+-+---+---+-+---",
           r"    X    |    X", r"   / '---+---' \ ", r"  /      |      \ "]
    body = art(web, 72, 16)
    bug = f'<rect x="-3" y="-13" width="78" height="18" fill="{BG}"/>' + mono(0, 0, '/\\(oo)/\\', GREEN)
    body += move('crawl', bug)
    css = ('.crawl{transform:translate(120px,70px);animation:crawl 10s ease-in-out infinite}'
           '@keyframes crawl{0%,100%{transform:translate(70px,34px)}25%{transform:translate(180px,50px)}'
           '50%{transform:translate(132px,70px)}75%{transform:translate(84px,116px)}}')
    return body, css


def race():
    track = ['.' + '-' * 30 + '.'] + ['|' + ' ' * 30 + '|'] * 4 + ["'" + '-' * 30 + "'"]
    body = art(track, 18, 30) + art(['.' + '-' * 18 + '.', '|    PIT  WALL    |', "'" + '-' * 18 + "'"], 72, 48, LINE)
    car = mono(-13, 5, 'o=o', GREEN, 15, 'font-weight="bold"')
    body += move('lap', car)
    css = ('.lap{transform:translate(40px,30px);animation:lap 4s linear infinite}'
           '@keyframes lap{0%{transform:translate(36px,30px)}38%{transform:translate(282px,30px)}'
           '50%{transform:translate(297px,115px)}88%{transform:translate(36px,115px)}100%{transform:translate(36px,30px)}}')
    return body, css


def gate():
    body = art(['=' * 36], 0, 116) + art([' o ' * 12], 0, 133)
    body += art(['.------.', '|  OK  |', "'-.  .-'", '  \\/'], 126, 8, BLUE)
    for i in range(2):
        letter = art(['.----.', r'| \/ |', "'----'"], 0, 72, FG)
        body += move('mail', letter, f'animation-delay:{-i * 3}s')
    css = ('.mail{animation:mail 6s linear infinite}'
           '@keyframes mail{0%{transform:translateX(0)}30%,62%{transform:translateX(96px)}100%{transform:translateX(270px)}}')
    return body, css


def ranking():
    bars = [('cv-a', 9, 2), ('cv-b', 22, 0), ('cv-c', 14, 1), ('cv-d', 5, 3)]
    body, css = '', ''
    for i, (name, score, rank) in enumerate(bars):
        row = mono(36, 36 + i * 26, name, FG) + mono(90, 36 + i * 26, '#' * score, GREEN if rank == 0 else BLUE)
        body += move(f'r{i}', row)
        shift = (rank - i) * 26
        css += (f'.r{i}{{animation:r{i} 6s ease-in-out infinite}}'
                f'@keyframes r{i}{{0%,20%,100%{{transform:translateY(0)}}45%,85%{{transform:translateY({shift}px)}}}}')
    return body, css


def farm():
    stages = [['      ', '      ', '  .   '], ['      ', '  v   ', '  |   '], ['  Y   ', r' \|/  ', '  |   '], [r' @Y@  ', r' \|/  ', '  |   ']]
    body = ''
    for n, stage in enumerate(stages):
        plants = art([line * 6 for line in stage], 0, 82, GREEN)
        body += move(f'g{" g3" if n == 3 else ""}', plants, f'animation-delay:{n * 2 - 8}s')
    body += art(['^' * 36], 0, 133)
    drone = art(['-o-   -o-', r'  \[#]/', '   : :'], 0, 14, BLUE)
    body += move('drone', drone)
    css = ('.g{opacity:0;animation:grow 8s steps(1) infinite}@keyframes grow{0%{opacity:1}25%{opacity:0}}'
           '.drone{transform:translateX(100px);animation:fly 7s ease-in-out infinite alternate}'
           '@keyframes fly{from{transform:translateX(0)}to{transform:translateX(240px)}}')
    return body, css


def ticker():
    body = art(['.' + '-' * 34 + '.', '|  NEWSBOT            [ on air ]  |', '|' + '-' * 34 + '|', '|' + ' ' * 34 + '|',
                '|' + '-' * 34 + '|', "'" + '-' * 34 + "'"], 0, 30)
    strip = 'ask > summarise > compare > cite sources >   '
    body += f'<svg x="9" y="66" width="306" height="24">{move("tick", mono(0, 17, strip * 3, FG))}</svg>'
    css = f'.tick{{animation:tick 9s linear infinite}}@keyframes tick{{to{{transform:translateX(-{len(strip) * 9}px)}}}}'
    return body, css


def camera():
    body = art(['      _______', ' ____|  [_]  |______', '|     .-----.    o  |', "|    /  .-.  \\      |",
                '|   |  ( O )  |     |', "|    \\  '-'  /      |", "|_____'-----'_______|"], 66, 32, FG)
    body += move('flash', art([r'\ | /', '-- * --', r'/ | \ '], 243, 16, GREEN))
    css = '.flash{animation:flash 3s steps(1) infinite}@keyframes flash{0%{opacity:1}12%{opacity:0}24%{opacity:1}36%,100%{opacity:0}}'
    return body, css


PROJECTS = [
    ('open-web-catcher', 'Open Web Catcher', spider, 'browser agents that collect evidence', '126 runs, 97.6% tool-call success',
     'https://github.com/arfaouiahmed1/Open-Web-Catcher'),
    ('pitwall-ml', 'PitWall ML', race, 'lap-time forecasts and race strategy', '1.27 s mean error on 3931 test laps',
     'https://github.com/arfaouiahmed1/PitWall-ML'),
    ('huntflow', 'HuntFlow', gate, 'job applications from my own evidence', 'nothing moves on without my approval',
     'https://github.com/arfaouiahmed1/huntflow'),
    ('signalrank', 'SignalRank', ranking, 'matches CVs to jobs', 'BM25, full-text and vector search',
     'https://github.com/arfaouiahmed1/signalrank'),
    ('farmwise', 'FarmWise', farm, 'crop and disease vision, a team project', 'YOLOv8, CatBoost, Gemma and FAISS',
     'https://github.com/arfaouiahmed1/Data-Farmers-FarmWise-4DS3'),
    ('newsbot', 'NewsBot AI', ticker, 'news app with a Gemini assistant', 'runs on sample articles',
     'https://github.com/arfaouiahmed1/NewBot-AI'),
    ('portfolio', 'Portfolio', camera, 'case studies and my photography', 'built with Next.js',
     'https://ahmed-arfaoui-portfolio.vercel.app'),
]


def card(narrow, title, artwork, first, second):
    width, height = (520, 260) if narrow else (1200, 180)
    drawing, css = artwork()
    x, y = (24, 188) if narrow else (400, 68)
    body = [f'<g transform="translate({98 if narrow else 28},{6 if narrow else 14})">{drawing}</g>',
            text(x, y, title, GREEN, 24, 'font-weight="bold"'),
            text(x, y + 32, first, FG, 18 if narrow else 20),
            text(x, y + 60, second, MUTED, 17 if narrow else 18)]
    if not narrow:
        body.append(f'<path d="M376 24V156" stroke="{LINE}" stroke-dasharray="4 6"/>')
        body.append(mono(1140, 100, '-->', BLUE, 18))
    return svg(width, height, body, f'{title}: {first}, {second}.', css)


STOPS = [
    ('school', '2019 - 2026', 'maths prep, then', 'software and AI'),
    ('CMR Tunisie', 'Jul - Aug 2024', 'sales forecasting', 'ARIMA to Prophet'),
    ('ESPRIT', 'Jun - Aug 2025', 'silhouette +15%', 'under 200 ms'),
    ('VERMEG', 'Aug - Sep 2025', '50+ XML to Java', '90% accurate'),
    ('Soft Stars', 'Dec 25 - Jun 26', 'built Open Web', 'Catcher'),
    ('next stop', '2026', 'looking for', 'AI/ML work'),
]


def journey(narrow):
    width, height = (520, 680) if narrow else (1200, 300)
    body = [figlet(24, 26, 'internships', 11, font='small')]
    # The train waits at each station, then runs to the next one.
    step = 100 / len(STOPS)
    points = [(0, i * 96) if narrow else (i * 196, 0) for i in range(len(STOPS))]
    frames = ''.join(f'{i * step:.1f}%,{i * step + step * .6:.1f}%{{transform:translate({x}px,{y}px)}}' for i, (x, y) in enumerate(points))
    css = f'.train{{animation:ride 18s ease-in-out infinite}}@keyframes ride{{{frames}}}'
    if narrow:
        body.append(''.join(mono(54, 106 + n * 16, '||', LINE) for n in range(33)))
        for i, (name, dates, first, second) in enumerate(STOPS):
            y = 112 + i * 96
            body.append(mono(49, y, '(o)', GREEN) + text(100, y, name, BLUE, 18, 'font-weight="bold"')
                        + text(300, y, dates, MUTED, 15) + text(100, y + 26, f'{first} {second}', FG, 16))
        body.append(move('train', f'<rect x="42" y="96" width="42" height="36" fill="{BG}"/>' + art(['[##]', ' vv '], 45, 110, FG)))
    else:
        body.append(mono(24, 150, '=' * 128, MUTED) + mono(24, 164, ' |  ' * 32, LINE))
        for i, (name, dates, first, second) in enumerate(STOPS):
            x = 110 + i * 196
            body.append(text(x, 196, '(o)', GREEN, 16, 'text-anchor="middle"'))
            for n, (line, colour) in enumerate(((name, BLUE), (dates, MUTED), (first, FG), (second, FG))):
                body.append(text(x, 222 + n * 20, line, colour, 16 if n == 0 else 14, 'text-anchor="middle"'))
        train = art(['    o O', ' __||____   ____', '|  [][]  |-|[][]|>', " 'o----o'   'o--o'"], 14, 88, FG)
        body.append(move('train', train))
    label = 'A train runs from school through internships at CMR Tunisie, ESPRIT, VERMEG and Soft Stars to looking for AI/ML work.'
    return svg(width, height, body, label, css)


def main():
    data = json.loads((ROOT / 'scripts/github-stats.json').read_text())
    scenes = {'hero': hero, 'galaxy': lambda narrow: galaxy(narrow, data), 'journey': journey}
    for slug, title, artwork, first, second, _ in PROJECTS:
        scenes[f'card-{slug}'] = lambda narrow, args=(title, artwork, first, second): card(narrow, *args)
    for name, build in scenes.items():
        (ROOT / f'assets/{name}.svg').write_text(build(False))
        (ROOT / f'assets/{name}-narrow.svg').write_text(build(True))


if __name__ == '__main__':
    main()

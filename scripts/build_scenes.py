"""Build the README's animated ASCII graphics, each in a wide and a phone layout.

Usage: pip install opencv-python-headless numpy pillow pyfiglet && python scripts/build_scenes.py
All text lives here; repository languages and stars come from scripts/github-stats.json.
"""
import json
import math
import random
from html import escape

import numpy as np
import pyfiglet

import scenes3d
from portrait import ROOT, ascii_portrait

# One background, two text greys, and the gold and blue of the portfolio site.
BG, LINE, FG, MUTED, GOLD, BLUE = '#0d1117', '#30363d', '#e6edf3', '#8b949e', '#e0b04f', '#94bbdf'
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


def figlet(x, y, word, size, fill=GOLD, font='standard'):
    rows = pyfiglet.figlet_format(word, font=font, width=300).rstrip().split('\n')
    return ''.join(mono(x, round(y + i * size * 1.1, 1), row, fill, size) for i, row in enumerate(rows) if row.strip())


def typed(index, content, step=.12):
    return f'<g class="type" style="animation-delay:{index * step:.2f}s">{content}</g>'


def hero(narrow):
    width, height = (520, 1220) if narrow else (1200, 650)
    dots = ''.join(f'<circle cx="{24 + i * 20}" cy="22" r="6" fill="{c}"/>' for i, c in enumerate(('#ff5f57', '#febc2e', '#28c840')))
    body = [dots, f'<path d="M0 44H{width}" stroke="{LINE}"/>']
    size, step, left = (7.1, 7.9, 21) if narrow else (7.95, 8.6, 24)
    for i, row in enumerate(ascii_portrait()):
        body.append(typed(i, mono(left, 74 + i * step, row, FG, size), .03))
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
    body.append(typed(1, text(x, y, 'ahmed@github:~$ whoami', GOLD, 17)))
    for i, (key, value) in enumerate(info):
        row = y + 34 + i * 30
        body.append(typed(i + 2, text(x, row, key, BLUE) + text(x + 100, row, value)))
    end = y + 34 + len(info) * 30 + 10
    body.append(text(x, end, '$', GOLD) + f'<rect class="cursor" x="{x + 20}" y="{end - 14}" width="9" height="17" fill="{FG}"/>')
    label = 'ASCII portrait of Ahmed Arfaoui beside a list of role, location, focus and tools.'
    return svg(width, height, body, label)


def galaxy(narrow, data):
    rng = random.Random(7)
    width, height = (520, 810) if narrow else (1200, 640)
    cx, cy = width / 2, 428 if narrow else 345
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
                colour = GOLD if t < .12 else BLUE if t < .5 else MUTED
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
    names = [('Open-Web-Catcher', 'open-web-catcher'), ('huntflow', 'huntflow'), ('pursivo', 'pursivo'),
             ('PitWall-ML', 'pitwall-ml'), ('signalrank', 'signalrank'), ('RepForge', 'repforge'),
             ('Data-Farmers-FarmWise-4DS3', 'farmwise'), ('NewBot-AI', 'newsbot-ai'), ('awcc-controls', 'awcc-controls')]
    hues = ['#79c0ff', '#ffa657', '#d2a8ff', '#ff7b72', '#56d4dd', '#f778ba', '#7ee787', '#e3b341', '#a5b4fc']
    # Every planet turns at the same rate, so their spacing on the orbits never closes up.
    css, planets = '', []
    for i, ((name, label), hue) in enumerate(zip(names, hues)):
        rx, ry = ((76, 105), (175, 215), (192, 300))[i % 3] if narrow else ((250, 105), (395, 170), (505, 222))[i % 3]
        spin = [f'{k * 2.5:g}%{{transform:translate({cx + rx * math.cos(math.tau * (i / 9 + k / 40)):.1f}px,'
                f'{cy + ry * math.sin(math.tau * (i / 9 + k / 40)):.1f}px)}}' for k in range(41)]
        css += f'.p{i}{{animation:o{i} 90s linear infinite}}@keyframes o{i}{{{"".join(spin)}}}'
        repo = repos.get(name)
        note = repo['language'] if repo else 'Python / TypeScript'
        ball = scenes3d.planet(i)
        halo = f'stroke="{BG}" stroke-width="5" paint-order="stroke" text-anchor="middle"'
        art_rows = ''.join(mono(-33, -36 + n * 11, row, hue, 10) for n, row in enumerate(ball))
        x, y = cx + rx * math.cos(math.tau * i / 9), cy + ry * math.sin(math.tau * i / 9)
        planets.append(f'<g class="p{i}" transform="translate({x:.1f} {y:.1f})"><circle cy="-10" r="33" fill="{BG}"/>{art_rows}'
                       + text(0, 40, label, FG, 16, halo + ' font-weight="bold"') + text(0, 58, note, MUTED, 13, halo) + '</g>')
    body += planets
    body.append(text(cx, cy + 6, '( me )', FG, 20, f'text-anchor="middle" font-weight="bold" stroke="{BG}" stroke-width="7" paint-order="stroke"'))
    return svg(width, height, body, 'My projects as planets orbiting a spiral galaxy, all drawn in text characters.', css)


def art(rows, x=0, y=0, fill=MUTED, extra=''):
    return ''.join(mono(x, y + i * 17, row, fill, 15, extra) for i, row in enumerate(rows) if row.strip())


def move(cls, content, style=''):
    return f'<g class="{cls}" style="{style}">{content}</g>'


SITE = 'https://ahmed-arfaoui-portfolio.vercel.app'
# Slug, title, scene, two caption lines and link. Figures come from the case studies on SITE.
PROJECTS = [
    ('open-web-catcher', 'Open Web Catcher', 'globe', 'a team of agents, each with its own role',
     'finds m3u8 streams to flag for beIN SPORTS', f'{SITE}/projects/open-web-catcher'),
    ('pitwall-ml', 'PitWall ML', 'road', 'lap-time forecasts and pit-stop timing',
     '0.302 s mean error, baseline is 0.419 s', f'{SITE}/projects/pitwall-ml'),
    ('speech-emotion', 'Speech Emotion', 'voice', 'hears emotion in recorded speech',
     'team project, 82.1% to 94.3% on EmoDB', f'{SITE}/projects/speech-emotion-recognition'),
    ('signalrank', 'SignalRank', 'ripple', 'ranks job adverts against a CV',
     'full-text plus vector search, in progress', f'{SITE}/projects/signalrank'),
    ('farmwise', 'FarmWise', 'field', 'crop disease and weed detection',
     'team project, 95% disease accuracy', f'{SITE}/projects/farmwise'),
    ('huntflow', 'HuntFlow', 'radar', 'finds job adverts, drafts applications',
     'records stay on my machine, in progress', f'{SITE}/projects/huntflow'),
    ('newsbot', 'NewsBot AI', 'ticker', 'summarises news and explains its labels',
     'team project, FLAN-T5 with LoRA and SHAP', f'{SITE}/projects/newsbot-ai'),
    ('portfolio', 'Portfolio', 'blobs', 'case studies, photos and F1 mini-games',
     'built with Next.js', SITE),
]


# Dim, middle and bright shades for each scene; the fourth level is always white.
SHADES = {
    'globe': ('#1f4e79', '#3b8eea', '#9bd0ff'), 'road': ('#5c2b2e', '#e5534b', '#ffb3ad'),
    'radar': ('#1d5a2f', '#3fb950', '#a2f5b0'), 'ripple': ('#155e63', '#2bb3c0', '#9df1f5'),
    'field': ('#3d5a1e', '#7fb83a', '#d5f28f'), 'ticker': ('#6b4a12', '#e3a02f', '#ffdf94'),
    'voice': ('#6b2a5b', '#e05fb4', '#ffbfe6'), 'blobs': ('#2f4d73', '#d6a648', '#ffe2a1'),
}
CARD_FRAMES = {'globe': 36}  # 24 for every other scene, at 6 frames a second


def card(narrow, title, scene, first, second):
    width, height = (520, 560) if narrow else (1200, 396)
    cols, rows, focus = (86, 32, .5) if narrow else (200, 36, .69)
    # On the wide card the scene fades out towards the text on its left.
    veil = None if narrow else lambda x: np.clip((x - .4) / .14, 0, 1)
    shades = (*SHADES[scene], '#ffffff')
    count = CARD_FRAMES.get(scene, 24)
    frames = scenes3d.render(getattr(scenes3d, scene), cols, rows, focus, count, veil)
    body = []
    for i, levels in enumerate(frames):
        drawn = ''.join(f'<g fill="{shade}">' + ''.join(run(line, r) for r, line in enumerate(level) if line.strip()) + '</g>'
                        for shade, level in zip(shades, levels))
        body.append(f'<g class="k{"" if i else " f0"}" style="animation-delay:{(i - count) / 6:.3f}s">{drawn}</g>')
    longest = max(len(r.rstrip()) for r in pyfiglet.figlet_format(title, width=300).split('\n'))
    size = min(13, 472 / longest / .6)
    x, y = (24, 392) if narrow else (32, 150)
    body.append(figlet(x, y, title, round(size, 2), shades[2]))
    body.append(text(x, y + 112, first, FG, 19) + text(x, y + 141, second, MUTED, 17))
    css = f'.k{{opacity:0;font-size:10px;animation:k {count / 6:g}s steps(1) infinite}}@keyframes k{{0%{{opacity:1}}{100 / count:.4f}%{{opacity:0}}}}'
    return svg(width, height, body, f'{title}: {first}, {second}.', css)


def run(line, row):
    """One row of scene characters, starting at its first visible one."""
    body = line.lstrip()
    start = len(line) - len(body)
    return (f'<text x="{start * scenes3d.CELL_W}" y="{row * scenes3d.CELL_H + 9}" xml:space="preserve" '
            f'textLength="{len(body) * scenes3d.CELL_W}">{escape(body, quote=False)}</text>')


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
            body.append(mono(49, y, '(o)', GOLD) + text(100, y, name, BLUE, 18, 'font-weight="bold"')
                        + text(300, y, dates, MUTED, 15) + text(100, y + 26, f'{first} {second}', FG, 16))
        body.append(move('train', f'<rect x="42" y="96" width="42" height="36" fill="{BG}"/>' + art(['[##]', ' vv '], 45, 110, FG)))
    else:
        body.append(mono(24, 150, '=' * 128, MUTED) + mono(24, 164, ' |  ' * 32, LINE))
        for i, (name, dates, first, second) in enumerate(STOPS):
            x = 110 + i * 196
            body.append(text(x, 196, '(o)', GOLD, 16, 'text-anchor="middle"'))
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

"""Build the README's terminal portrait and repository galaxy as animated SVGs.

Usage: pip install opencv-python-headless numpy && python scripts/build_scenes.py
Repository data comes from docs/github-stats.json; the profile text is below.
"""
import json
import math
import random
from html import escape
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BG, BAR, FG, MUTED, GREEN, CYAN, AMBER = '#0d1117', '#161b22', '#e6edf3', '#7d8590', '#3fb950', '#56d4dd', '#e3b341'
FRAMES = 16
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
OUTLINE = [(122, 205), (124, 140), (142, 95), (180, 68), (215, 63), (265, 75), (298, 115), (307, 160), (303, 213),
           (314, 212), (316, 262), (303, 272), (292, 315), (345, 335), (415, 370), (445, 460), (0, 460), (0, 366),
           (36, 350), (36, 325), (90, 297), (138, 281), (138, 272), (124, 250), (121, 222), (133, 214)]


def ascii_portrait(cols=84, rows=50):
    image = cv2.imread(str(ROOT / 'assets/portrait-source.jpg'))
    h, w = image.shape[:2]
    # GrabCut, seeded with a hand-traced outline of this photo (460 px coordinates).
    # Retrace OUTLINE if you replace assets/portrait-source.jpg.
    outline = (np.array(OUTLINE) * (w / 460, h / 460)).astype(np.int32)
    inside = cv2.fillPoly(np.zeros((h, w), np.uint8), [outline], 1)
    edge = np.ones((15, 15), np.uint8)
    mask = np.full((h, w), cv2.GC_BGD, np.uint8)
    mask[cv2.dilate(inside, edge) == 1] = cv2.GC_PR_BGD
    mask[inside == 1] = cv2.GC_PR_FGD
    mask[cv2.erode(inside, edge, iterations=2) == 1] = cv2.GC_FGD
    cv2.grabCut(image, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
    person = np.isin(mask, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)

    top, bottom, left, right = int(h * .10), int(h * .90), int(w * .13), int(w * .83)
    gray = cv2.bilateralFilter(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), 9, 30, 9)
    gray = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(4, 4)).apply(gray)
    gray = cv2.addWeighted(gray, 1.6, cv2.GaussianBlur(gray, (0, 0), 5), -.6, 0).astype(np.float32)
    # Fade the clothing (everything low down except the neck) so the face leads.
    fade = np.zeros((h, w), np.float32)
    fade[int(h * .66):] = 1
    neck = (np.array([(150, 290), (290, 290), (268, 420), (215, 445), (165, 405)]) * (w / 460, h / 460)).astype(np.int32)
    cv2.fillPoly(fade, [neck], 0)
    fade = cv2.GaussianBlur(fade, (0, 0), 7)
    face = np.percentile(gray[int(h * .2):int(h * .65), int(w * .32):int(w * .64)], (4, 98))
    tone = np.clip((gray - face[0]) / (face[1] - face[0]), 0, 1) * (1 - .65 * fade)
    small = cv2.resize(tone[top:bottom, left:right], (cols, rows), interpolation=cv2.INTER_AREA)
    keep = cv2.resize(person[top:bottom, left:right].astype(np.float32), (cols, rows), interpolation=cv2.INTER_AREA)
    ramp = ".:-=+*#%@"
    return [''.join(ramp[int(small[y, x] ** 1.2 * (len(ramp) - 1))] if keep[y, x] > .5 else ' '
                    for x in range(cols)) for y in range(rows)]


def text(x, y, value, fill=FG, size=16, extra=''):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" xml:space="preserve" {extra}>{escape(value)}</text>'


def window(width, height, title, body, label):
    dots = ''.join(f'<circle cx="{24 + i * 20}" cy="20" r="6" fill="{c}"/>' for i, c in enumerate(('#ff5f57', '#febc2e', '#28c840')))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{escape(label)}" font-family="{FONT}">
<style>
.l{{animation:in .35s ease-out both}} .t{{animation:tw 4s ease-in-out infinite}} .c{{animation:bl 1.1s steps(1) infinite}}
.f{{opacity:0;animation:fr 8s steps(1) infinite}} .b{{animation:bob 5s ease-in-out infinite}} .s{{animation:shoot 9s linear infinite both}} .scan{{animation:scan 6s linear infinite}}
@keyframes fr{{0%{{opacity:1}} 6.25%{{opacity:0}}}} @keyframes bob{{50%{{transform:translateY(-7px)}}}} @keyframes scan{{from{{transform:translateY(0)}}to{{transform:translateY(580px)}}}}
@keyframes shoot{{0%{{transform:translate(0,0);opacity:1}} 14%{{transform:translate(1330px,120px);opacity:1}} 15%,100%{{transform:translate(1330px,120px);opacity:0}}}}
@keyframes in{{from{{opacity:0}}}} @keyframes tw{{50%{{opacity:.25}}}} @keyframes bl{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.l,.t,.c,.f,.b,.s,.scan{{animation:none}} .f0{{opacity:1}} .s,.scan{{display:none}}}}
</style>
<rect width="{width}" height="{height}" rx="14" fill="{BG}"/>
<path d="M0 14Q0 0 14 0H{width - 14}Q{width} 0 {width} 14V40H0Z" fill="{BAR}"/>
{dots}{text(width / 2, 26, title, MUTED, 15, 'text-anchor="middle"')}
{body}
</svg>
'''


def terminal(data):
    body = [f'<g class="l" style="animation-delay:{i * .045:.2f}s">'
            + text(24, 68 + i * 11.4, row, '#c9d1d9', 10.6, 'textLength="520" lengthAdjust="spacingAndGlyphs"') + '</g>'
            for i, row in enumerate(ascii_portrait())]
    body.append(f'<rect class="scan" x="20" y="48" width="528" height="12" fill="{GREEN}" opacity=".14"/>')
    repos = [r for r in data['repos'] if r['name'] != data['owner']]
    stars = sum(r['stars'] for r in repos)
    info = [
        ('head', 'ahmed@github'),
        ('Name', 'Ahmed Arfaoui'),
        ('Role', 'AI / ML Engineer'),
        ('Location', 'Tunis, Tunisia'),
        ('Degree', 'Software Eng., Data Science & AI'),
        ('School', 'ESPRIT 2026, Mention Excellent'),
        ('', ''),
        ('head', 'stack'),
        ('Languages', 'Python, TypeScript, Java'),
        ('ML', 'PyTorch, scikit-learn, LightGBM'),
        ('Agents', 'LangGraph, LangChain, Playwright'),
        ('Backend', 'FastAPI, Django, PostgreSQL'),
        ('Ops', 'Docker, Azure, Grafana'),
        ('', ''),
        ('head', 'now'),
        ('Focus', 'browser agents, retrieval, forecasting'),
        ('Status', 'looking for AI/ML engineering work'),
        ('', ''),
        ('head', f"github ({data['observed_on']})"),
        ('Repos', f'{len(repos)} public projects'),
        ('Stars', str(stars)),
    ]
    for i, (key, value) in enumerate(info):
        y = 76 + i * 25
        if key == 'head':
            line = text(580, y, value, GREEN, 17, 'font-weight="bold"') + f'<path d="M{590 + len(value) * 10.4} {y - 5}H1170" stroke="#30363d"/>'
        elif key:
            line = text(580, y, key, CYAN) + text(712, y, value)
        else:
            continue
        body.append(f'<g class="l" style="animation-delay:{.4 + i * .09:.2f}s">{line}</g>')
    body.append(text(580, 628, 'ahmed@github:~$', GREEN) + f'<rect class="c" x="736" y="614" width="9" height="17" fill="{FG}"/>')
    label = 'ASCII portrait of Ahmed Arfaoui, AI / ML Engineer in Tunis, beside a terminal profile listing stack and focus.'
    return window(1200, 660, 'ahmed@github: ~$ ./whoami', '\n'.join(body), label)


def galaxy(data):
    rng = random.Random(7)
    cx, cy, cell_w, cell_h = 600, 330, 9, 15
    stars = []
    for arm in (0, math.pi):
        for _ in range(850):
            t = rng.random()
            stars.append((t, arm + t * 3.6 + rng.gauss(0, .2), rng.gauss(0, 9), rng.gauss(0, 6),
                          rng.choice('@#*+' if t < .15 else '*+:..' if t < .55 else ':....')))
    body = []
    # Two identical arms, so turning half a circle loops seamlessly.
    for frame in range(FRAMES):
        turn = frame * math.pi / FRAMES
        layers = {}
        for t, angle, jx, jy, glyph in stars:
            radius = 30 + 470 * t
            x = cx + radius * math.cos(angle + turn) + jx
            y = cy + radius * math.sin(angle + turn) * .46 + jy
            if 20 < x < 1180 and 56 < y < 600:
                colour = AMBER if t < .12 else '#a5b4fc' if t < .5 else '#6e7681'
                layers.setdefault((round(y / cell_h), colour), {})[round(x / cell_w)] = glyph
        rows = []
        for (gy, colour), cells in sorted(layers.items()):
            first, last = min(cells), max(cells)
            line = ''.join(cells.get(i, ' ') for i in range(first, last + 1))
            rows.append(text(first * cell_w, gy * cell_h, line, colour, 14,
                             f'textLength="{len(line) * cell_w}" lengthAdjust="spacingAndGlyphs"'))
        body.append(f'<g class="f{" f0" if not frame else ""}" style="animation-delay:{frame * .5 - FRAMES * .5:.1f}s">{"".join(rows)}</g>')
    for i, (y, delay) in enumerate(((90, 0), (540, 3.5), (200, 6))):
        body.append(f'<g class="s" style="animation-delay:{delay}s">{text(-90, y, "-----=*", FG, 14)}</g>')
    names = {r['name']: r for r in data['repos']}
    # (repository, label, x, y): projects featured in the README sit nearer the core.
    places = [
        ('Open-Web-Catcher', 'open-web-catcher', 430, 255), ('PitWall-ML', 'pitwall-ml', 765, 270),
        ('huntflow', 'huntflow', 470, 420), ('signalrank', 'signalrank', 755, 405),
        ('Data-Farmers-FarmWise-4DS3', 'farmwise', 190, 190), ('NewBot-AI', 'newsbot-ai', 990, 175),
        ('pursivo', 'pursivo', 215, 500), ('RepForge', 'repforge', 955, 500), ('awcc-controls', 'awcc-controls', 600, 120),
    ]
    colours = {'Python': '#58a6ff', 'TypeScript': CYAN, 'Jupyter Notebook': '#f0883e', 'Kotlin': '#bc8cff', 'QML': GREEN}
    for name, label, x, y in places:
        repo = names.get(name)
        # Open Web Catcher is not in the owned-public-repo snapshot.
        language = repo['language'] if repo else None
        stars = repo['stars'] if repo else 0
        note = ' · '.join(filter(None, [language, f'★{stars}' if stars else None])) or 'browser agents'
        width = max(len(label) * 10, len(note) * 8) + 24
        body.append(f'<g class="b" style="animation-delay:-{rng.random() * 5:.1f}s">')
        body.append(f'<rect x="{x - width / 2}" y="{y - 14}" width="{width}" height="50" rx="8" fill="{BG}" opacity=".88"/>')
        body.append(text(x, y + 6, f'✦ {label}', colours.get(language, FG), 16, 'text-anchor="middle" font-weight="bold"'))
        body.append(text(x, y + 27, note, MUTED, 13, 'text-anchor="middle"') + '</g>')
    body.append(f'<rect x="{cx - 62}" y="{cy - 14}" width="124" height="28" rx="8" fill="{BG}"/>')
    body.append(text(cx, cy + 6, '( ahmed )', AMBER, 18, 'text-anchor="middle" font-weight="bold"'))
    label = 'Spiral galaxy drawn in text characters with Ahmed Arfaoui at the centre and his projects as stars.'
    return window(1200, 620, 'ahmed@github: ~$ ls --galaxy projects/', '\n'.join(body), label)

"""Builds the README and its halftone graphics.

    pip install numpy pillow
    python scripts/build_scenes.py [name ...]

All text lives here. Project figures come from the repositories, GitHub counts from scripts/stats.json.
Every graphic has a day and a night version, a wide and a phone version, and a still for reduced motion.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import scenes
from halftone import BLUE, INK, MANGO, PALE, SCALE, TAU, Art, Sheet, save

ROOT = Path(__file__).resolve().parent.parent
FPS = 10
CASE = 'https://ahmed-arfaoui-portfolio.vercel.app'
STATS = json.loads((ROOT / 'scripts/stats.json').read_text())

ROLES = ['AI engineer', 'Data scientist', 'Full-stack engineer']

SKILLS = [
    ('Languages', 'HuntFlow, NewsBot, RepForge, VERMEG',
     'python Python|typescript TypeScript|javascript JavaScript|java Java|kotlin Kotlin|sql SQL'),
    ('Frontend and mobile', 'PitWall, HuntFlow, SignalRank, RepForge',
     'react React|nextjs Next.js|tailwind Tailwind|vite Vite|android Android|compose Compose'),
    ('Backend and data', 'Open Web Catcher, FarmWise, VERMEG, CMR',
     'fastapi FastAPI|django Django|spring Spring Boot|postgresql PostgreSQL|pandas Pandas|powerbi Power BI'),
    ('Machine learning', 'PitWall, FarmWise, Speech Emotion, churn model',
     'pytorch PyTorch|tensorflow TensorFlow|sklearn scikit-learn|lightgbm LightGBM|yolo YOLOv8|shap SHAP'),
    ('Agents and retrieval', 'Open Web Catcher, HuntFlow, Soft Stars',
     'langgraph LangGraph|langchain LangChain|mcp MCP|rag RAG|n8n n8n|playwright Playwright'),
    ('Delivery', 'MLOps pipeline, HuntFlow, SignalRank, PitWall',
     'docker Docker|actions CI/CD|mlflow MLflow|dvc DVC|grafana Grafana|linux Linux'),
]

STOPS = [
    ('CMR Tunisie', 'BI and data science', 'Jul to Aug 2024', 'Power BI dashboards', 'and sales forecasts'),
    ('ESPRIT', 'Data science', 'Jun to Aug 2025', 'student grouping,', 'served with FastAPI'),
    ('VERMEG', 'Data science', 'Aug to Sep 2025', 'old XML to Java', 'with Spring AI'),
    ('Soft Stars', 'AI and agents', 'Dec 2025 to Jun 2026', 'Open Web Catcher,', 'with LangGraph'),
    ('Above and Beyond AI', 'Founding engineer', 'Aug to Nov 2026', 'LightGBM cover picker', 'and automation'),
    ('Next stop', 'Open to work', 'now', 'AI, data science', 'or full stack'),
]

PLANETS = [('Open Web Catcher', 'LangGraph'), ('PitWall ML', 'LightGBM'), ('HuntFlow', 'Next.js'), ('SignalRank', 'React'), ('FarmWise', 'YOLOv8'),
           ('NewsBot AI', 'scikit-learn'), ('pursivo', 'Kotlin'), ('RepForge', 'Compose'), ('AWCC Controls', 'QML')]

# slug, title, picture, two lines, stack, case study
PROJECTS = [
    ('open-web-catcher', 'Open Web Catcher', scenes.maze, 'A team of agents, each with its own role.',
     'Finds m3u8 streams to flag for beIN SPORTS.', ['LangGraph', 'MCP', 'FastAPI', 'Next.js'], '/projects/open-web-catcher'),
    ('pitwall-ml', 'PitWall ML', scenes.track, 'Lap-time forecasts and pit-stop timing.',
     '0.652 s mean error. The baseline is 0.677 s.', ['LightGBM', 'FastAPI', 'Next.js', 'Tailwind'], '/projects/pitwall-ml'),
    ('huntflow', 'HuntFlow', scenes.agents, 'Agents work on the job you pick.',
     'Runs locally, never applies without asking.', ['LangGraph', 'Next.js', 'TypeScript', 'SQLite'], '/projects/huntflow'),
    ('signalrank', 'SignalRank', scenes.ranking, 'Ranks job adverts against a CV.',
     'Every search stage measured on benchmarks.', ['React', 'FastAPI', 'BM25', 'MiniLM'], '/projects/signalrank'),
    ('farmwise', 'FarmWise', scenes.rows, 'Crop disease and weed detection.',
     'Team project, from leaf photo to diagnosis.', ['Next.js', 'Django', 'PyTorch', 'YOLOv8'], '/projects/farmwise'),
    ('speech-emotion', 'Speech Emotion', scenes.voice, 'Hears emotion in recorded speech.',
     'Team project. Turns sound into pictures.', ['TensorFlow', 'Librosa', 'Diffusion models'], '/projects/speech-emotion-recognition'),
    ('newsbot', 'NewsBot AI', scenes.words, 'Reads the mood of financial news.',
     'Team project. Shows which words decided.', ['React', 'TypeScript', 'FastAPI', 'scikit-learn'], '/projects/newsbot-ai'),
    ('repforge', 'RepForge', scenes.barbell, 'Android workout log, quick between sets.',
     'Rebuilding it, design system first.', ['Kotlin', 'Jetpack Compose', 'Room', 'Firebase'], '/projects/repforge'),
    ('awcc-controls', 'AWCC Controls', scenes.fans, 'The Alienware panel Dell never made.',
     'Thermal modes, fans and CPU limits on Linux.', ['QML', 'Python', 'Linux'], '/projects/awcc-controls'),
    ('portfolio', 'Portfolio', scenes.blobs, 'Case studies, photos and F1 mini-games.',
     'The long version of this page.', ['Next.js', 'React'], ''),
]


def spray(a, t, count, centre, spread, seed=5):
    """Specks of ink drifting in small circles around a centre."""
    rng = np.random.default_rng(seed)
    far, angle = rng.random(count) ** .7, rng.random(count) * TAU
    x = centre[0] + spread[0] * far * np.cos(angle) + 9 * np.cos(TAU * t + angle * 3)
    y = centre[1] + spread[1] * far * np.sin(angle) + 9 * np.sin(TAU * t + angle * 3)
    size, tone = rng.random(count) ** 5 * 15 * (.4 + far), rng.choice([PALE, PALE, BLUE], count)
    for i in np.argsort(size):
        if size[i] < 3:
            c, r = int((x[i] + a.w / 2) / a.pitch), int((y[i] + a.h / 2) / a.pitch)
            if 0 <= c < a.v.shape[1] and 0 <= r < a.v.shape[0]:
                a.v[r, c], a.c[r, c] = .35 + .22 * size[i], tone[i]
        else:
            a.disc(x[i], y[i], size[i], .9, tone[i])


def portrait(a, t, cx, cy, size, night):
    """The photo as coloured dots, standing in front of a slowly turning badge."""
    x, y = a.x - cx, a.y - cy
    r, q = np.hypot(x, y), np.arctan2(y, x)
    badge = lambda scale, turn: r - size * scale * (.5 + .036 * np.cos(9 * q + turn))
    turn = TAU * t
    a.put(a.edge(badge(1.045, turn)), 1, MANGO)
    for scale, tone, full in ((1, BLUE, .95), (.78, PALE, .95), (.56, BLUE, .75)):
        a.put(a.edge(badge(scale, turn)), full, tone)
    photo = Image.open(ROOT / 'scripts/portrait.webp')
    w = size * .98
    h = w * photo.height / photo.width
    grid = photo.resize((round(w / a.pitch), round(h / a.pitch)), Image.LANCZOS)
    pixels = np.asarray(grid).astype(float)
    rows, cols = pixels.shape[:2]
    top = round((cy + size * .53 - h + a.h / 2) / a.pitch)
    left = round((cx - w / 2 + a.w / 2) / a.pitch)
    colour, alpha = pixels[..., :3], pixels[..., 3] / 255
    light = colour @ [.299, .587, .114] / 255
    colour = np.clip((colour - 128) * 1.12 + (138 if night else 126), 0, 255)
    dots = (.66 + .34 * light) if night else (1 - .3 * light)
    # Below the shoulders the photo is cut to the badge. The head is free to stick out.
    area = np.s_[top:top + rows, left:left + cols]
    inside = (badge(1, turn)[area] < 0) | (y[area] < -size * .1)
    on = (alpha > .5) & inside
    a.v[area] = np.where(on, np.round(dots * 12) / 12, a.v[area])
    a.tint = np.full((*a.v.shape, 3), np.nan)
    a.tint[area] = np.where(on[..., None], np.round(colour / 12) * 12, np.nan)


def hero(narrow, theme):
    width, height = (516, 900) if narrow else (1200, 600)
    sheet = Sheet(width, height, theme)
    x, limit = (26, 490) if narrow else (56, 610)
    big = 118 if narrow else 150
    sheet.text(x - 4, 128 if narrow else 176, 'Ahmed', big, 800, 60, above=True)
    sheet.text(x - 4, 218 if narrow else 296, 'Arfaoui', big * .84, 800, 118 if narrow else 128, above=True)
    y = 258 if narrow else 348
    for i, line in enumerate(('I build agents, train models,', 'and make the app around them.')):
        sheet.text(x, y + i * 30, line, 22, 500, above=True)
    y += 58
    for i, role in enumerate(ROLES):
        w = (178, 178, 232)[i] if not narrow else (150, 150, 198)[i]
        left = x + ((i % 2) * (w + 10) if i < 2 else 0)
        top = y + (i // 2) * 52
        sheet.rect(left, top, w, 42, 21, '#d5a64b' if i == 0 else 'chip', above=True)
        sheet.text(left + w / 2, top + 21, role, 18 if not narrow else 16, 650, 100, '#101b2b' if i == 0 else 'text', 'mm', True)
    sheet.text(x, height - 34 if not narrow else y + 126, 'Tunis, Tunisia. ESPRIT software engineering, 2026.', 16, 500, fill='soft', above=True, halo='paper')

    def pictures():
        for f in range(6 * FPS):
            t, a = f / (6 * FPS), Art(width, height, 3, 0)
            cx, cy, size = (0, 222, 392) if narrow else (345, 30, 450)
            spray(a, t, 420 if narrow else 900, (cx, cy), (330, 330) if narrow else (560, 420))
            portrait(a, t, cx, cy, size, theme == 'night')
            yield [(a, 0, 0)]
    return sheet.frames(pictures())


def logo(name, size):
    """A tool's logo. Tools without a free logo get a plain drawing of what they do."""
    path = ROOT / f'scripts/logos/{name}.png'
    n = round(size * SCALE)
    if path.exists():
        image = Image.open(path).convert('RGBA')
        return image.crop(image.getbbox()).resize([round(v * n / max(image.crop(image.getbbox()).size)) for v in image.crop(image.getbbox()).size], Image.LANCZOS)
    image = Image.new('RGBA', (256, 256))
    d, ink, blue, mango = ImageDraw.Draw(image), '#19324f', '#3f6593', '#d5a64b'
    if name == 'sql':
        for y, c in ((176, ink), (110, blue), (44, mango)):
            d.rounded_rectangle([36, y - 4, 220, y + 48], 24, fill=c)
    elif name == 'powerbi':
        for x, y, c in ((30, 140, ink), (100, 84, blue), (170, 24, mango)):
            d.rounded_rectangle([x, y, x + 54, 232], 14, fill=c)
    elif name == 'lightgbm':
        d.line([(128, 50), (62, 130), (28, 210)], ink, 16, 'curve')
        d.line([(128, 50), (194, 130), (228, 210)], ink, 16, 'curve')
        d.line([(62, 130), (100, 210)], ink, 16)
        for x, y, c in ((128, 48, mango), (62, 130, blue), (194, 130, blue), (28, 212, ink), (100, 212, ink), (228, 212, mango)):
            d.ellipse([x - 27, y - 27, x + 27, y + 27], fill=c)
    elif name == 'shap':
        for y, x0, x1, c in ((30, 128, 236, mango), (84, 128, 196, mango), (138, 52, 128, blue), (192, 92, 128, blue)):
            d.rounded_rectangle([x0, y, x1, y + 36], 10, fill=c)
        d.rectangle([123, 14, 133, 244], fill=ink)
    elif name == 'rag':
        for y, w in ((36, 150), (84, 110), (132, 70)):
            d.rounded_rectangle([24, y, 24 + w, y + 24], 12, fill=blue)
        d.ellipse([92, 84, 204, 196], outline=ink, width=22)
        d.line([(188, 182), (232, 228)], mango, 28)
    return image.resize((n, n), Image.LANCZOS)


def heading(sheet, x, y, title, note=None, narrow=False):
    sheet.text(x, y, title, 38 if narrow else 46, 800, 135, above=True, halo='paper')
    if note:
        sheet.text(x, y + 32, note, 16, 500, fill='soft', above=True, halo='paper')


def skills(narrow, theme):
    width, pad = (516, 22) if narrow else (1200, 44)
    across, groups = (3, 1) if narrow else (6, 2)
    panel_w = (width - pad * 2 - 20 * (groups - 1)) / groups
    tile_h = 104
    panel_h = 78 + tile_h * (6 // across)
    top = 124
    height = round(top + (panel_h + 20) * (len(SKILLS) // groups) + pad - 20)
    sheet = Sheet(width, height, theme)
    heading(sheet, pad, 66, 'Skills and tools', 'And where I used them.', narrow)
    plates = []
    for k, (title, used, items) in enumerate(SKILLS):
        x, y = pad + (k % groups) * (panel_w + 20), top + (k // groups) * (panel_h + 20)
        sheet.rect(x, y, panel_w, panel_h, 24, 'panel')
        sheet.text(x + 20, y + 32, title, 21, 700, 110, above=True)
        sheet.text(x + 20, y + 54, used, 14.5, 500, fill='soft', above=True)
        step = (panel_w - 20) / across
        for n, item in enumerate(items.split('|')):
            name, label = item.split(' ', 1)
            cx, cy = x + 10 + (n % across + .5) * step, y + 104 + n // across * tile_h
            sheet.rect(cx - 28, cy - 28, 56, 56, 17, 'plate', above=True)
            mark = logo(name, 35)
            sheet.front.paste(mark, (round(cx * SCALE - mark.width / 2), round(cy * SCALE - mark.height / 2)), mark)
            sheet.text(cx, cy + 53, label, 13.5 if not narrow else 16, 600, 90 if len(label) > 9 else 100, anchor='ms', above=True)
            plates.append((cx - width / 2, cy - height / 2))

    def pictures():
        count = 6 * FPS
        for f in range(count):
            t, a = f / count, Art(width, height, 4.5, 0)
            corner = np.clip((a.x / a.w + .5) * 1.6 - .8 - np.maximum(a.y + a.h / 2 - 96, 0) / 60, 0, 1)
            a.put(corner > .02, corner * .7, PALE)
            for cx, cy in plates:
                # A ring of dots lights up around each logo as the wave passes.
                near = np.round((.5 + .5 * np.cos(TAU * ((cx * .8 + cy) / 520 - t))) ** 3 * 4) / 4
                d = np.abs(a.box_distance(cx, cy, 33, 33, 20))
                a.put(d < 2.6 + 2 * near, .3 + .7 * near, MANGO if near > .5 else PALE)
            yield [(a, 0, 0)]
    return sheet.frames(pictures())


def journey(narrow, theme):
    width, height, tall = (516, 930, 270) if narrow else (1200, 540, 310)
    top = 60 if narrow else 64
    sheet = Sheet(width, height, theme)
    heading(sheet, 22 if narrow else 44, 66, "Where I've worked", None, narrow)
    ruler = Art(width, tall)
    for x, name in scenes.coaches(ruler):
        px, py = x + ruler.w / 2, top + ruler.h / 2 + ruler.h * .36 - 37
        if px > 40:
            sheet.text(px, py, name, 17, 800, 105, '#d5a64b' if theme == 'day' else '#19324f', 'mm', True)
    for i, (name, role, dates, first, second) in enumerate(STOPS):
        if narrow:
            y = top + tall + 34 + i * 95
            for args in ((62, y, name, 21, 800, 108), (62, y + 24, role, 16, 650, 100, 'text')):
                sheet.text(*args)
            sheet.text(494, y, dates, 14, 500, fill='soft', anchor='rs')
            sheet.text(62, y + 47, f'{first} {second}', 16, 500, fill='soft')
        else:
            x = 100 + i * 200
            y = top + tall + 48
            sheet.text(x, y, name, 18, 800, 100, anchor='ms')
            sheet.text(x, y + 25, role, 16, 650, anchor='ms')
            sheet.text(x, y + 47, dates, 14.5, 500, fill='soft', anchor='ms')
            sheet.text(x, y + 73, first, 15.5, 500, anchor='ms')
            sheet.text(x, y + 93, second, 15.5, 500, anchor='ms')

    def pictures():
        count = 6 * FPS
        for f in range(count):
            t, a, line = f / count, Art(width, tall, ground=0), Art(*((40, 580) if narrow else (width, 36)), ground=0)
            scenes.railway(a, t)
            length = line.h if narrow else line.w
            s = (line.y if narrow else line.x) + length / 2
            off = line.x if narrow else line.y
            line.put((np.abs(off) < 3) & (np.mod(s, 13.5) < 4.5), .7, PALE)
            head = t * length
            near = (s < head) & (head - s < 150) & (np.abs(off) < 3)
            line.put(near, 1 - (head - s) / 170, MANGO)
            for i in range(6):
                at = (28 + i * 95 if narrow else 100 + i * 200)
                lit = 0 <= head - at < 150
                p = (0, at - length / 2) if narrow else (at - length / 2, 0)
                line.disc(*p, 12 + 3 * lit, 1, MANGO if lit or i == 5 else INK)
                line.disc(*p, 5, 1 if lit or i == 5 else 0, INK)
            yield [(a, 0, top), (line, 12 if narrow else 0, top + tall + (0 if narrow else 0))]
    return sheet.frames(pictures())


def galaxy(narrow, theme):
    width, height = (516, 800) if narrow else (1200, 640)
    sheet = Sheet(width, height, theme)
    heading(sheet, 22 if narrow else 44, 66, "Things I've built", 'Nine projects. Each planet is one of them.', narrow)
    if narrow:
        reach, squash, middle = 225, 1.25, 40
        spots = [(-150, -205), (20, -235), (165, -180), (-165, -30), (170, 5), (-150, 150), (150, 185), (-75, 270), (95, 265)]
    else:
        reach, squash, middle = 500, .44, 30
        spots = [(-270, -140), (150, -170), (-490, -60), (-120, 165), (440, -110), (300, 110), (-390, 130), (505, 90), (90, 190)]
    rng = np.random.default_rng(4)
    count = 2600
    far = rng.random(count // 2) ** .62
    angle = 2.5 * np.log1p(far * 5) + rng.normal(0, .3, count // 2)
    half = [far, angle, rng.normal(0, 8, count // 2), rng.normal(0, 8, count // 2) * squash + middle, .3 + .6 * rng.random(count // 2)]
    # The second arm repeats the first, half a turn on. Its offsets match, so half a turn looks the same.
    seeds = [np.concatenate([v, v + np.pi if i == 1 else v]) for i, v in enumerate(half)]
    size = 23 if narrow else 27
    for (name, stack), (x, y) in zip(PLANETS, spots):
        px, py = x + width / 2, y + middle + height / 2 + size
        sheet.text(px, py + 25, name, 17, 750, 100, anchor='ms', above=True, halo='paper')
        sheet.text(px, py + 43, stack, 14, 500, fill='soft', anchor='ms', above=True, halo='paper')

    def pictures():
        for f in range(6 * FPS):
            t, a = f / (6 * FPS), Art(width, height, 3.75, 0)
            twinkle = np.random.default_rng(2).random(a.x.shape)
            a.put(twinkle > .994, .3 + .4 * (.5 + .5 * np.sin(TAU * (t * 2 + twinkle * 900))), PALE)
            a.y = a.y - middle  # the galaxy sits a little below the centre
            scenes.spiral(a, t, reach, squash, seeds)
            for i, (x, y) in enumerate(spots):
                scenes.planet(a, t, x, y, size, i)
            yield [(a, 0, 0)]
    return sheet.frames(pictures())


def card(narrow, theme, title, scene, first, second, stack):
    width, height = (516, 510) if narrow else (1200, 360)
    sheet = Sheet(width, height, theme)
    art_w, art_h, left, top = (width - 24, 300, 12, 12) if narrow else (610, height - 32, width - 610 - 16, 16)
    sheet.rect(left, top, art_w, art_h, 20, 'panel')
    x, y = (28, 362) if narrow else (48, 118)
    sheet.text(x - 2, y, title, 36 if narrow else 44, 800, 118 if len(title) < 14 else 104)
    sheet.text(x, y + 34 + 4 * (not narrow), first, 19 if narrow else 21, 550)
    sheet.text(x, y + 62 + 6 * (not narrow), second, 19 if narrow else 21, 500, fill='soft')
    sheet.chips(x, y + 88 + 10 * (not narrow), stack, 500 if narrow else 560, 15 if narrow else 16)
    inner_w, inner_h = art_w - 28, art_h - 28
    if scene is scenes.maze:
        k = min(inner_w / 560, inner_h / 330)
        for name, corner, dx, dy in scenes.AGENTS:
            px, py = scenes.MAZE[corner]
            sheet.text(left + art_w / 2 + px * k + dx * k, top + art_h / 2 + py * k + dy * k, name, 14, 650, anchor='mm', above=True, halo='panel')

    def pictures():
        for f in range(6 * FPS):
            a = Art(inner_w, inner_h)
            scene(a, f / (6 * FPS))
            yield [(a, left + (art_w - a.w) / 2, top + (art_h - a.h) / 2)]
    return sheet.frames(pictures())


def github(narrow, theme):
    """Public activity as a city: one tower for each repository."""
    towers = STATS['commits_by_repository']
    if narrow:
        best = sorted(towers, key=towers.get)[-6:]
        towers = {k: v for k, v in towers.items() if k in best}
    width, height, top, tall = (516, 650, 250, 320) if narrow else (1200, 540, 150, 310)
    sheet = Sheet(width, height, theme)
    heading(sheet, 22 if narrow else 44, 66, 'On GitHub', None, narrow)
    numbers = [('commits', 'commits'), ('pull_requests', 'pull requests'), ('merged', 'merged'), ('repositories', 'public repos')]
    for i, (key, label) in enumerate(numbers):
        x, y = (22 + i % 2 * 240, 146 + i // 2 * 78) if narrow else (430 + i * 200, 78)
        sheet.text(x, y, str(STATS[key]), 58 if narrow else 66, 800, 120, above=True, halo='paper')
        sheet.text(x + 2, y + 23, label, 16, 600, fill='soft', above=True, halo='paper')
    side = 12 if narrow else 30
    step = (width - side * 2) / len(towers)
    for i, (name, value) in enumerate(towers.items()):
        x = side + (i + .5) * step
        sheet.text(x, top + tall + 24, name, 15 if narrow else 17, 700, anchor='ms')
        sheet.text(x, top + tall + 44, str(value), 15, 600, fill='soft', anchor='ms')
    sheet.text(width - 24, height - 10, f'Commits per public repository, {STATS["observed"]}', 13, 500, fill='soft', anchor='rs')

    def pictures():
        for f in range(6 * FPS):
            a = Art(width - side * 2, tall, 3.75, 0)
            scenes.city(a, f / (6 * FPS), list(towers.values()))
            yield [(a, side, top)]
    return sheet.frames(pictures())


GRAPHICS = {'hero': hero, 'skills': skills, 'journey': journey, 'galaxy': galaxy, 'github': github,
            **{f'card-{p[0]}': p[1:6] for p in PROJECTS}}


def build(job):
    name, theme, narrow = job
    graphic = GRAPHICS[name]
    frames = graphic(narrow, theme) if callable(graphic) else card(narrow, theme, *graphic)
    save(ROOT / f'assets/{name}-{theme}{"-narrow" if narrow else ""}', frames, FPS, still=25)


def picture(name, alt):
    """One README image. The browser picks by theme, screen width and motion setting."""
    lines = []
    for theme, narrow, still in product(('day', 'night'), (True, False), (True, False)):
        rules = ['(prefers-color-scheme: light)'] * (theme == 'day') + ['(max-width: 600px)'] * narrow + ['(prefers-reduced-motion: reduce)'] * still
        if rules:
            path = f'assets/{name}-{theme}{"-narrow" * narrow}{"-still" * still}.webp'
            lines.append(f'  <source media="{" and ".join(rules)}" srcset="{path}">\n')
    return f'<picture>\n{"".join(lines)}  <img src="assets/{name}-night.webp" alt="{alt}" width="100%">\n</picture>'


def readme():
    tools = ' '.join(f'{title}: ' + ', '.join(i.split(' ', 1)[1] for i in items.split('|')) + '.' for title, _, items in SKILLS)
    stops = '. '.join(f'{name}, {role}, {dates}: {first} {second}' for name, role, dates, first, second in STOPS)
    parts = [
        picture('hero', f'Portrait of Ahmed Arfaoui made of dots. {", ".join(ROLES)}. Tunis, Tunisia.'),
        f'[Portfolio]({CASE}) · [LinkedIn](https://www.linkedin.com/in/ahmedarfaoui99/) · '
        '[Résumé](resume/Ahmed-Arfaoui-Resume.pdf) · [Email](mailto:ahmedarfaoui2000@gmail.com)',
        picture('skills', f'Skills and tools. {tools}'),
        picture('journey', f'Where I have worked. {stops}.'),
        picture('galaxy', 'My projects as planets in a spiral galaxy: ' + ', '.join(f'{n} ({s})' for n, s in PLANETS) + '.'),
        *(f'<a href="{CASE}{link}">\n' + picture(f'card-{slug}', f'{title}. {first} {second} {", ".join(stack)}.') + '\n</a>'
          for slug, title, _, first, second, stack, link in PROJECTS),
        '<a href="https://github.com/arfaouiahmed1?tab=repositories">\n' + picture(
            'github', f'Public GitHub activity on {STATS["observed"]}: {STATS["commits"]} commits, {STATS["pull_requests"]} pull requests '
            f'({STATS["merged"]} merged), {STATS["repositories"]} repositories.') + '\n</a>',
    ]
    (ROOT / 'README.md').write_text('\n\n'.join(parts) + '\n')


if __name__ == '__main__':
    jobs = list(product(sys.argv[1:] or GRAPHICS, ('day', 'night'), (False, True)))
    with ProcessPoolExecutor() as pool:
        list(pool.map(build, jobs))
    readme()

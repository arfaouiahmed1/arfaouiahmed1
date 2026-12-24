"""Build the README's animated ASCII graphics, each in a wide and a phone layout, and the README's cards.

Usage: pip install opencv-python-headless numpy pillow pyfiglet && python scripts/build_scenes.py [name ...]
All text lives here. Figures come from the project repositories.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pyfiglet

import scenes3d
from portrait import ROOT, ascii_portrait
from raster import SCALE, Sheet, blit, rgb, save

BG, LINE, FG, MUTED, GOLD, BLUE = '#0d1117', '#30363d', '#e6edf3', '#8b949e', '#e0b04f', '#94bbdf'
FPS = 10
CASE = 'https://ahmed-arfaoui-portfolio.vercel.app'


def figlet(sheet, x, y, word, size, fill=GOLD, style='standard'):
    for i, row in enumerate(pyfiglet.figlet_format(word, font=style, width=300).rstrip().split('\n')):
        sheet.text(x, y + i * size * 1.1, row, fill, size)


def shades(*colours):
    return np.array([rgb(c) for c in colours])


INFO = [
    ('role', 'AI engineer, data scientist, full stack'), ('based', 'Tunis, Tunisia'),
    ('degree', 'software engineering, ESPRIT 2026'), ('code', 'Python, TypeScript, Java, Kotlin, SQL'),
    ('frontend', 'React, Next.js, Tailwind, Vite'), ('backend', 'FastAPI, Django, Spring Boot, REST'),
    ('ml', 'PyTorch, TensorFlow, scikit-learn'), ('agents', 'LangGraph, LangChain, MCP, RAG, n8n'),
    ('data', 'PostgreSQL, FAISS, Pandas, Power BI'), ('mobile', 'Android, Jetpack Compose'),
    ('ops', 'Docker, CI/CD, MLflow, Grafana, AWS'), ('status', 'open to AI, data and full stack work'),
]


def hero(narrow):
    width, height = (520, 1260) if narrow else (1200, 660)
    sheet = Sheet(width, height, BG)
    for i, colour in enumerate(('#ff5f57', '#febc2e', '#28c840')):
        sheet.draw.ellipse([(18 + i * 20) * SCALE, 16 * SCALE, (30 + i * 20) * SCALE, 28 * SCALE], fill=colour)
    sheet.draw.line([0, 44 * SCALE, width * SCALE, 44 * SCALE], fill=LINE)
    if narrow:
        figlet(sheet, 24, 652, 'AHMED', 14)
        figlet(sheet, 24, 744, 'ARFAOUI', 14)
    else:
        figlet(sheet, 572, 86, 'AHMED ARFAOUI', 12.5)
    x, y, size = (24, 858, 15) if narrow else (572, 196, 17)
    sheet.text(x, y, 'ahmed@github:~$ whoami', GOLD, 17)
    for i, (key, value) in enumerate(INFO):
        sheet.text(x, y + 34 + i * 29, key, BLUE, size)
        sheet.text(x + (90 if narrow else 104), y + 34 + i * 29, value, FG, size)
    end = y + 34 + len(INFO) * 29 + 8
    sheet.text(x, end, '$', GOLD, 17)

    chars, tone = ascii_portrait()
    # Navy shadows through to gold and cream highlights.
    stops = shades('#2a5484', '#4a80b5', '#a8763a', '#e9b65a', '#fff3d9')
    ramp = np.array([[np.interp(v, (0, .28, .5, .75, 1), stops[:, c]) for c in range(3)] for v in np.linspace(0, 1, 12)])
    rows, cols = chars.shape
    diagonal = (np.arange(cols)[None, :] + np.arange(rows)[:, None] * 1.4) / (cols + rows * 1.4)
    base, count = sheet.array(), 4 * FPS
    for f in range(count):
        image = base.copy()
        # A band of light sweeps across, then rests for the second half of the loop.
        glint = np.exp(-((diagonal - (f / count * 2.4 - .2)) / .05) ** 2)
        level = np.clip(tone * 11 + glint * 3, 0, 11).astype(int)
        left, top = (8, 78) if narrow else (28, 88)
        blit(image, chars, level, ramp, left, top, (6, 11))
        if f // 5 % 2 == 0:
            cx, cy = round((x + 20) * SCALE), round((end - 14) * SCALE)
            image[cy:cy + 22, cx:cx + 12] = rgb(FG)
        yield image


PLANETS = [
    ('open-web-catcher', 'LangGraph, Next.js', '#79c0ff'), ('pitwall-ml', 'Next.js, FastAPI', '#ff7b72'),
    ('huntflow', 'Next.js, LangGraph', '#7ee787'), ('signalrank', 'React, FastAPI', '#56d4dd'),
    ('farmwise', 'Next.js, Django', '#b5e36b'), ('newsbot-ai', 'React, FastAPI', '#ffa657'),
    ('pursivo', 'Kotlin, Compose', '#d2a8ff'), ('repforge', 'Kotlin, Compose', '#f778ba'),
    ('awcc-controls', 'QML, Linux', '#a5b4fc'),
]


def galaxy(narrow):
    width, height = (516, 810) if narrow else (1200, 630)
    cols, rows, count = width // 6, int(height / 11.25), 8 * FPS
    g = scenes3d.Grid(cols, rows, .5)
    if narrow:
        reach, squash = 230, 1.35
        spots = [(-128, -145), (128, -145), (-150, 45), (150, 45), (-115, 215), (115, 215),
                 (-128, -280), (128, -280), (0, 330)]
    else:
        reach, squash = 520, .47
        spots = [(-215, -95), (215, -95), (-265, 95), (265, 95), (-450, -10), (450, -10), (-455, 200), (455, 200), (0, 205)]
        spots = [(x, y - 12) for x, y in spots]
    rng = np.random.default_rng(7)
    far = rng.random(1500 if narrow else 2200)
    arm = np.repeat([0, np.pi], len(far) // 2)
    # The second arm copies the first, so half a turn looks the same as none.
    far[len(far) // 2:] = far[:len(far) // 2]
    jitter = np.tile(rng.normal(0, .2, len(far) // 2), 2)
    side = np.where(arm == 0, 1, -1)
    jx, jy = np.tile(rng.normal(0, 7, len(far) // 2), 2) * side, np.tile(rng.normal(0, 6, len(far) // 2), 2) * side
    arms = far, arm + far * 3.7 + jitter, jx, jy, np.clip(.75 - far * .75 + np.tile(rng.random(len(far) // 2), 2) * .22, .08, 1)
    hue = np.hypot(g.x, g.y / squash) / reach
    palette = shades('#46536b', '#5f8fc0', GOLD, '#fff0cf', *[c for _, _, c in PLANETS], '#ffffff')
    sky = np.where(hue < .13, 3, np.where(hue < .3, 2, np.where(hue < .62, 1, 0)))
    labels = Sheet(width, height, BG)
    halo = {'halo': BG, 'anchor': 'ms'}
    for i, ((name, stack, _), (x, y)) in enumerate(zip(PLANETS, spots)):
        labels.text(g.cx + x, g.cy + y + 50, name, FG, 16, True, **halo)
        labels.text(g.cx + x, g.cy + y + 68, stack, MUTED, 13, **halo)
    figlet(labels, 24, 28, 'projects', 11, style='small')
    text = labels.array()
    ink = np.abs(text - rgb(BG)).sum(2) > 0
    keep = np.zeros((rows, cols), bool)
    keep[:7, :38] = True
    for (name, stack, _), (x, y) in zip(PLANETS, spots):
        half = max(len(name) * 9.7, len(stack) * 7.9) / 2 + 6
        keep |= (np.abs(g.x - x) < half) & (g.y - y > 30) & (g.y - y < 76)
    base = np.zeros_like(text) + rgb(BG)
    for f in range(count):
        t = f / count
        lum, level = scenes3d.galaxy(g, t, reach, squash, arms), sky.copy()
        lum[keep] = 0
        for i, (x, y) in enumerate(spots):
            ball, on = scenes3d.planet(g, t, x, y, 34, i)
            clear = np.hypot(g.x - x, g.y - y) < 42
            lum = np.where(on, ball, np.where(clear, 0, lum))
            level = np.where(on, 4 + i, level)
        image = base.copy()
        blit(image, scenes3d.characters(lum), level, palette, 0, 0)
        image[ink] = text[ink]
        yield image


# Slug, title, scene, what it does, a detail, the stack, and the case study it links to.
PROJECTS = [
    ('open-web-catcher', 'Open Web Catcher', 'globe', 'a team of agents, each with its own role',
     'finds m3u8 streams to flag for beIN SPORTS', 'LangGraph, MCP, FastAPI, Next.js', '/projects/open-web-catcher'),
    ('pitwall-ml', 'PitWall ML', 'road', 'lap-time forecasts and pit-stop timing',
     '0.652 s mean error, baseline is 0.677 s', 'LightGBM, FastAPI, Next.js, Tailwind', '/projects/pitwall-ml'),
    ('speech-emotion', 'Speech Emotion', 'voice', 'hears emotion in recorded speech',
     'team project, 82.1% to 94.3% on EmoDB', 'TensorFlow, Librosa, diffusion models', '/projects/speech-emotion-recognition'),
    ('signalrank', 'SignalRank', 'ripple', 'ranks job adverts against a CV',
     'every search stage measured on benchmarks', 'React, FastAPI, BM25, MiniLM', '/projects/signalrank'),
    ('farmwise', 'FarmWise', 'field', 'crop disease and weed detection',
     'team project, 95% disease accuracy', 'Next.js, Django, PyTorch, YOLOv8', '/projects/farmwise'),
    ('huntflow', 'HuntFlow', 'radar', 'finds job adverts, drafts applications',
     'records stay on my machine, in progress', 'Next.js, TypeScript, LangGraph, SQLite', '/projects/huntflow'),
    ('newsbot', 'NewsBot AI', 'ticker', 'reads the mood of financial news',
     'team project, shows which words decided', 'React, TypeScript, FastAPI, scikit-learn', '/projects/newsbot-ai'),
    ('portfolio', 'Portfolio', 'blobs', 'case studies, photos and F1 mini-games',
     'the long version of this page', 'Next.js, React', ''),
]
# Dim, middle and bright shades for each scene; the fourth level is always white.
SHADES = {
    'globe': ('#1f4e79', '#3b8eea', '#9bd0ff'), 'road': ('#5c2b2e', '#e5534b', '#ffb3ad'),
    'radar': ('#1d5a2f', '#3fb950', '#a2f5b0'), 'ripple': ('#155e63', '#2bb3c0', '#9df1f5'),
    'field': ('#3d5a1e', '#7fb83a', '#d5f28f'), 'ticker': ('#6b4a12', '#e3a02f', '#ffdf94'),
    'voice': ('#6b2a5b', '#e05fb4', '#ffbfe6'), 'blobs': ('#2f4d73', '#d6a648', '#ffe2a1'),
}
SECONDS = {'globe': 6}  # every other scene loops in 4


def card(narrow, title, scene, first, second, stack):
    cols, rows, focus = (86, 32, .5) if narrow else (200, 36, .69)
    width, height = (516, 590) if narrow else (1200, 405)
    sheet = Sheet(width, height, BG)
    longest = max(len(r.rstrip()) for r in pyfiglet.figlet_format(title, width=300).split('\n'))
    x, y = (22, 398) if narrow else (32, 136)
    bright = SHADES[scene][2]
    figlet(sheet, x, y, title, min(13, 468 / longest / .602), bright)
    sheet.text(x, y + 112, first, FG, 19)
    sheet.text(x, y + 141, second, MUTED, 17)
    sheet.text(x, y + 170, stack, bright, 17)
    base, palette = sheet.array(), shades(*SHADES[scene], '#ffffff')
    # On the wide card the scene fades out towards the text on its left.
    veil = None if narrow else lambda u: np.clip((u - .4) / .14, 0, 1)
    for chars, level in scenes3d.render(getattr(scenes3d, scene), cols, rows, focus, SECONDS.get(scene, 4) * FPS, veil):
        image = base.copy()
        blit(image, chars, level, palette, 0, 0)
        yield image


STOPS = [
    ('CMR Tunisie', 'BI and data science', 'Jul - Aug 2024', 'two Power BI dashboards', 'and sales forecasts'),
    ('ESPRIT', 'data science', 'Jun - Aug 2025', 'student grouping model', 'served with FastAPI'),
    ('VERMEG', 'data science', 'Aug - Sep 2025', '50+ XML configs to Java', 'with Spring AI'),
    ('Soft Stars', 'AI and agents', 'Dec 2025 - Jun 2026', 'built Open Web Catcher', 'with LangGraph'),
    ('next stop', 'open to work', 'now', 'AI, data science', 'or full stack'),
]


def journey(narrow):
    width, height, rows = (516, 780, 30) if narrow else (1200, 452, 33)
    cell = 4.5, 8.25
    top, count = rows * cell[1], 8 * FPS
    base = []
    # One still sheet per lit station.
    for lit in range(len(STOPS)):
        sheet = Sheet(width, height, BG)
        for i, (name, role, dates, first, second) in enumerate(STOPS):
            here = i == lit
            lamp, title = ('(@)', '#fff0cf') if here else ('(o)', GOLD)
            if narrow:
                y = top + 34 + i * 100
                sheet.draw.line([36 * SCALE, (y + 8) * SCALE, 36 * SCALE, (y + 80) * SCALE], fill=LINE, width=2)
                sheet.text(36, y, lamp, title, 17, here, 'ms')
                sheet.text(66, y, name, title, 19, True)
                sheet.text(494, y, dates, MUTED, 14, anchor='rs')
                sheet.text(66, y + 24, role, BLUE, 16)
                sheet.text(66, y + 47, f'{first} {second}', FG, 15)
            else:
                x = 120 + i * 240
                sheet.text(x, top + 28, lamp, title, 17, here, 'ms')
                for n, (line, colour, size) in enumerate(((name, title, 19), (role, BLUE, 16), (dates, MUTED, 14), (first, FG, 15), (second, FG, 15))):
                    sheet.text(x, top + 60 + n * 24, line, colour, size, n == 0, 'ms')
        figlet(sheet, 24, 28, 'internships', 11, style='small')
        base.append(sheet.array())
    palette = shades('#33507a', '#c08a35', '#f0cd84', '#ffffff')
    title = 9, 62
    for f, (chars, level) in enumerate(scenes3d.render(scenes3d.railway, int(width / cell[0]), rows, .5, count, cell=cell)):
        image = base[f * len(STOPS) // count].copy()
        chars[:title[0], :title[1]] = ' '
        blit(image, chars, level, palette, 0, 0, (6, 11))
        yield image


def scenes():
    out = {'hero': hero, 'galaxy': galaxy, 'journey': journey}
    return out | {f'card-{p[0]}': p[1:6] for p in PROJECTS}


def build(job):
    name, narrow = job
    scene = scenes()[name]
    frames = scene(narrow) if callable(scene) else card(narrow, *scene)
    save(ROOT / f'assets/{name}{"-narrow" if narrow else ""}', frames, FPS, still=25)


def picture(name, alt):
    """One README image: phone, reduced-motion and default versions."""
    path = f'assets/{name}'
    return (f'<picture>\n  <source media="(max-width: 600px) and (prefers-reduced-motion: reduce)" srcset="{path}-narrow-still.webp">\n'
            f'  <source media="(prefers-reduced-motion: reduce)" srcset="{path}-still.webp">\n'
            f'  <source media="(max-width: 600px)" srcset="{path}-narrow.webp">\n'
            f'  <img src="{path}.webp" alt="{alt}" width="100%">\n</picture>')


def readme():
    skills = '. '.join(f'{key}: {value}' for key, value in INFO)
    stops = '. '.join(f'{name}, {role}, {dates}: {first} {second}' for name, role, dates, first, second in STOPS)
    parts = [
        picture('hero', f'ASCII portrait of Ahmed Arfaoui. {skills}.'),
        'AI, data science and full stack engineer. I build agents, models and the apps around them, and I measure how well they work.',
        f'[Portfolio]({CASE}) · [LinkedIn](https://www.linkedin.com/in/ahmedarfaoui99/) · '
        '[Résumé](resume/Ahmed-Arfaoui-Resume.pdf) · [Email](mailto:ahmedarfaoui2000@gmail.com)',
        picture('galaxy', 'My projects as planets in a spiral galaxy: ' + ', '.join(f'{n} ({s})' for n, s, _ in PLANETS) + '.'),
        *(f'<a href="{CASE}{link}">\n' + picture(f'card-{slug}', f'{title}: {first}, {second}. {stack}.') + '\n</a>'
          for slug, title, _, first, second, stack, link in PROJECTS),
        picture('journey', f'Internships. {stops}.'),
    ]
    (ROOT / 'README.md').write_text('\n\n'.join(parts) + '\n')


if __name__ == '__main__':
    jobs = [(name, narrow) for name in sys.argv[1:] or scenes() for narrow in (False, True)]
    with ProcessPoolExecutor() as pool:
        list(pool.map(build, jobs))
    readme()

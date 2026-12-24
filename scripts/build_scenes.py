"""Build every animated ASCII graphic in the README (run this one).

Usage: pip install opencv-python-headless numpy && python scripts/build_scenes.py
"""
import json

from build_terminal import AMBER, BG, CYAN, FG, GREEN, MUTED, ROOT, galaxy, terminal, text, window

CELL = 9
PURPLE, BLUE = '#bc8cff', '#58a6ff'


def mono(col, y, value, fill=FG, size=15, x0=24, extra=''):
    """One line on the character grid, so box edges stay aligned in any monospace font."""
    return text(x0 + col * CELL, y, value, fill, size,
                f'textLength="{len(value) * CELL}" lengthAdjust="spacingAndGlyphs" {extra}')


def scene(height, title, body, label, style=''):
    svg = window(1200, height, title, body, label)
    # Looping reveal: each .r line appears, holds, then clears and replays.
    extra = ('.r{animation:rev 14s ease-out infinite both} @keyframes rev{0%{opacity:0} 3%,94%{opacity:1} 100%{opacity:0}}'
             + style + '@media (prefers-reduced-motion:reduce){.r,.p,.g,.w,.m{animation:none!important} .p{display:none}}')
    return svg.replace('</style>', extra + '</style>')


def reveal(i, content, step=.25):
    return f'<g class="r" style="animation-delay:{i * step:.2f}s">{content}</g>'


def pipelines():
    projects = [
        ('open-web-catcher', BLUE, ['console', 'fastapi', 'langgraph', 'specialists', 'browser', 'evidence']),
        ('pitwall-ml', AMBER, ['race data', 'polars', 'lightgbm', 'conformal', 'simulator', 'dashboard']),
        ('huntflow', CYAN, ['job sources', 'dedupe', 'retrieval', 'langgraph', 'you approve', 'drafts']),
        ('signalrank', PURPLE, ['cv', 'bm25+vector', 'rank fusion', 'rerank?', 'ranking', 'metrics']),
    ]
    body = []
    for row, (name, colour, stages) in enumerate(projects):
        y = 78 + row * 112
        body.append(mono(0, y, f'$ ./{name} --trace', colour, extra='font-weight="bold"'))
        for i, stage in enumerate(stages):
            col = i * 22
            body.append(mono(col, y + 24, '+---------------+', MUTED))
            body.append(mono(col, y + 42, '|' + stage.center(15) + '|', FG))
            body.append(mono(col, y + 60, '+---------------+', MUTED))
            if i < len(stages) - 1:
                body.append(mono(col + 17, y + 42, '---->', colour))
                # A packet hops across each arrow in turn.
                body.append(f'<g class="p" style="animation-delay:{i * .6 + row * .2:.1f}s">'
                            f'<circle cx="{24 + (col + 17) * CELL}" cy="{y + 37}" r="5" fill="{colour}"/></g>')
    style = ('.p{opacity:0;animation:hop 3s linear infinite} '
             '@keyframes hop{0%{opacity:1;transform:translateX(0)} 20%{opacity:1;transform:translateX(45px)} 21%,100%{opacity:0}}')
    return scene(515, 'ahmed@github: ~$ ./run-all-pipelines', ''.join(body),
                 'ASCII flow diagrams of Open Web Catcher, PitWall ML, HuntFlow and SignalRank with data moving through them.', style)


def calibration():
    body = [mono(0, 74, '$ pitwall calibrate --nominal 80%   # 3,931 test laps', GREEN)]
    bars = [('coverage  raw', 58.4, 100, '58.4%', MUTED), ('coverage  calibrated', 78.6, 100, '78.6%', GREEN),
            ('width     raw', 1.20, 3, '1.20 s', MUTED), ('width     calibrated', 2.26, 3, '2.26 s', AMBER)]
    for i, (label, value, top, shown, colour) in enumerate(bars):
        y = 112 + i * 34 + (18 if i > 1 else 0)
        filled = round(value / top * 80)
        body.append(mono(0, y, label, FG) + mono(22, y, '.' * 80, '#30363d'))
        body.append(f'<g class="g" style="animation-delay:{i * .25}s">{mono(22, y, "#" * filled, colour)}</g>')
        body.append(mono(104, y, shown, FG))
    body.append(mono(86, 96, 'v target 80%', CYAN))
    body.append(mono(0, 280, 'Coverage moves toward the target. The interval gets wider to pay for it.', MUTED))
    style = ('.g{transform-origin:222px 0;animation:grow 7s ease-out infinite both} '
             '@keyframes grow{0%{transform:scaleX(0)} 30%,100%{transform:scaleX(1)}}')
    return scene(300, 'ahmed@github: ~$ plot calibration', ''.join(body),
                 'ASCII bar chart. Coverage rises from 58.4% to 78.6% against an 80% target while mean interval width grows from 1.20 to 2.26 seconds.', style)


def git_log():
    log = [
        ('*', 'HEAD -> main', '2026', 'looking for AI/ML engineering work', GREEN),
        ('*', 'soft-stars', 'Dec 2025 - Jun 2026', 'agentic systems intern: built Open Web Catcher', BLUE),
        ('*', 'vermeg', 'Aug - Sep 2025', 'data science intern: 50+ XML configs to Java', PURPLE),
        ('*', 'esprit-lab', 'Jun - Aug 2025', 'data science intern: FastAPI, RAG, clustering', CYAN),
        ('*', 'cmr-tunisie', 'Jul - Aug 2024', 'BI intern: sales forecasting', AMBER),
        ('*', 'esprit', '2022 - 2026', 'software engineering, data science & AI, Mention Excellent', FG),
        ('*', 'ipeib', '2019 - 2022', 'maths & physics prep. hard stretch, changed direction', MUTED),
    ]
    body = [mono(0, 74, '$ git log --graph --oneline career', GREEN)]
    for i, (node, ref, when, message, colour) in enumerate(log):
        y = 110 + i * 40
        line = (mono(0, y, node, AMBER) + mono(3, y, f'({ref})', colour, extra='font-weight="bold"')
                + mono(20, y, when, MUTED) + mono(42, y, message, FG))
        if i < len(log) - 1:
            line += mono(0, y + 20, '|', MUTED)
        body.append(reveal(len(log) - i, line, .45))
    return scene(378, 'ahmed@github: ~/career', ''.join(body),
                 'Career as a git log: IPEIB, ESPRIT, internships at CMR Tunisie, ESPRIT, VERMEG and Soft Stars, now looking for work.')


def languages(data):
    repos = [r for r in data['repos'] if r['name'] != data['owner'] and r['language']]
    counts = {}
    for repo in repos:
        counts[repo['language']] = counts.get(repo['language'], 0) + 1
    body = [mono(0, 74, f"$ cloc --by-repo   # primary language of {len(repos)} public projects, {data['observed_on']}", GREEN)]
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    for i, (name, count) in enumerate(ranked):
        y = 110 + i * 30
        body.append(mono(0, y, name, FG) + mono(20, y, '.' * 90, '#30363d'))
        body.append(f'<g class="g" style="animation-delay:{i * .2:.1f}s">{mono(20, y, "#" * round(count / len(repos) * 90), [BLUE, CYAN, PURPLE, AMBER, GREEN][i % 5])}</g>')
        body.append(mono(113, y, str(count), MUTED))
    style = ('.g{transform-origin:204px 0;animation:grow 7s ease-out infinite both} '
             '@keyframes grow{0%{transform:scaleX(0)} 30%,100%{transform:scaleX(1)}}')
    return scene(110 + len(ranked) * 30, 'ahmed@github: ~$ cloc', ''.join(body),
                 'Primary languages by repository: ' + ', '.join(f'{n} {c}' for n, c in ranked) + '.', style)


def footer():
    art = [
        r"    _        _   _       _           _ _     _ ",
        r"   | |   ___| |_( )___  | |__  _   _(_) | __| |",
        r"   | |  / _ \ __|// __| | '_ \| | | | | |/ _` |",
        r"   | |_|  __/ |_  \__ \ | |_) | |_| | | | (_| |",
        r"   |_____\___|\__| |___/ |_.__/ \__,_|_|_|\__,_|",
    ]
    body = [reveal(i, mono(40, 72 + i * 18, line, GREEN), .2) for i, line in enumerate(art)]
    body.append(f'<g class="m">{mono(0, 186, ">=[##]=>", AMBER)}</g>')
    wave = "~-._.-" * 40
    for i, colour in enumerate((BLUE, CYAN, PURPLE)):
        body.append(f'<g class="w" style="animation-duration:{3 + i}s">{mono(-6, 212 + i * 14, wave[:142], colour)}</g>')
    style = ('.w{animation:wave 3s linear infinite} @keyframes wave{to{transform:translateX(54px)}} '
             '.m{animation:fly 8s linear infinite} @keyframes fly{to{transform:translateX(1200px)}}')
    return scene(252, 'ahmed@github: ~$ ./contact', ''.join(body), "Let's build, in ASCII lettering over moving waves.", style)


def main():
    data = json.loads((ROOT / 'docs/github-stats.json').read_text())
    for name, svg in {
        'terminal': terminal(data), 'galaxy': galaxy(data), 'pipelines': pipelines(), 'calibration': calibration(),
        'gitlog': git_log(), 'languages': languages(data), 'footer': footer(),
    }.items():
        (ROOT / f'assets/{name}.svg').write_text(svg)


if __name__ == '__main__':
    main()

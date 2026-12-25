"""The halftone pictures. Each takes an Art and a time t in [0, 1), and every motion loops without a seam."""
import numpy as np

from halftone import BLUE, FAINT, INK, MANGO, PALE, TAU


def ease(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def along(points, u):
    """The point a fraction u along a polyline, and the part of the line behind it."""
    points = [np.array(p, float) for p in points]
    lengths = [np.hypot(*(b - a)) for a, b in zip(points, points[1:])]
    left, done = u * sum(lengths), [points[0]]
    for a, b, n in zip(points, points[1:], lengths):
        if left <= n:
            done.append(a + (b - a) * left / n)
            return done[-1], done
        left -= n
        done.append(b)
    return points[-1], done


# Open Web Catcher: agents take turns along the path until the stream is found inside the nested frames.
MAZE = [(-300, -118), (-222, -118), (-222, 112), (-40, 112), (198, 112), (198, -62), (62, -62), (62, 0)]
AGENTS = [('classify', 1, 14, -16), ('landing', 2, -14, 34), ('hosting', 3, 0, 34), ('player', 4, 6, 34), ('provider', 5, -8, -18), ('report', 6, -6, -18)]


def maze(a, t):
    k = min(a.w / 560, a.h / 330)
    path = [(x * k, y * k) for x, y in MAZE]
    for half_w, half_h, tone in ((228, 146, .5), (164, 104, .62), (104, 58, .75)):
        a.frame(62 * k, 0, half_w * k, half_h * k, 14 * k, 5, tone, PALE)
    a.line(path, 5, .55, PALE)
    u = ease(t / .82)
    head, trail = along(path, u)
    a.line(trail, 9, .95, INK)
    total, seen = sum(np.hypot(*np.subtract(q, p)) for p, q in zip(path, path[1:])), 0
    for i in range(1, 7):
        seen += np.hypot(*np.subtract(path[i], path[i - 1]))
        reached = u >= seen / total
        a.disc(*path[i], 12 * k, 1, INK if reached else PALE)
        if reached:
            a.disc(*path[i], 5 * k, 1, MANGO)
    found = u > .995
    pulse = .5 + .5 * np.sin(TAU * t * 8)
    a.disc(62 * k, 0, 34 * k, .16, FAINT)
    a.ring(62 * k, 0, (34 + 4 * pulse * found) * k, 8, 1, MANGO if found else BLUE)
    x, y = (a.x / k - 56), a.y / k
    a.put((x > -8) & (np.abs(y) < (20 - x) * .62), 1, MANGO if found else BLUE)
    if not found:
        a.disc(*head, 13 * k, 1, MANGO)


def track_points(a):
    s = np.linspace(0, TAU, 220, endpoint=False)
    r = 1 + .2 * np.sin(2 * s + .4) + .13 * np.sin(3 * s + 2) + .07 * np.sin(5 * s)
    return np.stack([a.w * .36 * r * np.cos(s) - a.w * .015, a.h * .33 * r * np.sin(s)], 1)


def track(a, t):
    """PitWall: a lap of the circuit, with the forecast car running just ahead inside its range."""
    p = track_points(a)
    d = np.hypot(a.x[..., None] - p[:, 0], a.y[..., None] - p[:, 1])
    near, where = d.min(-1), d.argmin(-1) / len(p)
    for reach in (26, 44):
        a.put(a.edge(np.abs(near - reach) - 1), .42, PALE)
    a.put(a.edge(near - 9), .6, PALE)
    behind = np.mod(t - where, 1)
    a.put(a.edge(near - 9) * (behind < .3), 1 - behind * 1.6, INK)
    ahead = np.mod(where - t, 1)
    a.put(a.edge(near - 8 - ahead * 90) * (ahead < .13), .75 - ahead * 3, MANGO)
    for at, colour, r in ((t + .1, MANGO, 13), (t, INK, 16)):
        a.disc(*p[int(at % 1 * len(p))], r, 1, colour)
    a.disc(*p[int(t * len(p))], 6, 1, MANGO)
    x, y = p[0]
    a.put((np.abs(a.y - y) < 5) & (np.abs(a.x - x) < 24), np.where(np.mod(np.floor(a.x / 9), 2) == 0, 1, .2), INK)


def voice(a, t):
    """Speech Emotion: a spectrogram scrolling past a reading line."""
    s = (a.x + a.w / 2) / a.w + t
    height = (a.h / 2 - a.y) / a.h
    speaking = np.clip(np.sin(TAU * s * 2) * 1.3 + .75 + .35 * np.sin(TAU * s * 5 + 1), 0, 1) * (np.sin(TAU * s * 7) > -.75)
    level = np.zeros_like(a.x)
    for base, bend, turns, wide, gain in ((.14, .035, 2, .035, 1), (.32, .07, 3, .04, .95), (.53, .08, 2, .045, .75), (.74, .05, 4, .04, .5)):
        centre = base + bend * np.sin(TAU * s * turns + base * 9)
        level = np.maximum(level, gain * np.exp(-((height - centre) / wide) ** 2))
    level *= speaking
    a.put(level > .1, .2 + .85 * level, np.where(level > .6, INK, np.where(level > .3, BLUE, PALE)))
    line = a.w * .18
    close = np.abs(a.x - line)
    a.put((close < 26) & (level > .3), .4 + .7 * level, MANGO)
    a.put(a.edge(close - 2), 1, MANGO)


def ranking(a, t):
    """SignalRank: adverts slide between the word order and the merged order."""
    before, after = [3, 0, 5, 1, 7, 2, 6, 4], range(8)
    mix = ease((t - .12) / .3) - ease((t - .62) / .3)
    row, left = a.h * .105, -a.w * .4
    for i, (p, q) in sorted(enumerate(zip(before, after)), reverse=True):
        y = (p + (q - p) * mix - 3.5) * row
        full = a.w * (.78 - .075 * i)
        word = full * (.42 + .3 * np.sin(i * 2.4) ** 2)
        thick = row * .3
        colour = MANGO if i == 0 else INK
        a.box(left + full / 2, y, full / 2, thick, thick, .62, MANGO if i == 0 else PALE)
        a.box(left + word / 2, y, word / 2, thick, thick, 1, colour if i == 0 else BLUE if i % 2 else INK)


def rows(a, t):
    """FarmWise: furrows of a field, with a scan circling over them and picking out the crop."""
    bend = 26 * np.sin(a.x / 95 + 1) + 16 * np.sin(a.x / 41 + a.y / 60)
    u = a.y * .92 + a.x * .28 + bend
    wave = .5 + .5 * np.cos(TAU * u / 19 - TAU * t * 2)
    a.put(wave > .3, .15 + .6 * wave, np.where(a.x + a.y * .5 > 0, BLUE, PALE))
    x, y = a.w * .22 * np.cos(TAU * t), a.h * .17 * np.sin(TAU * t * 2)
    d = np.hypot(a.x - x, a.y - y)
    reach = a.h * .27
    a.put((d < reach) & (wave > .25), .4 + .7 * wave, MANGO)
    a.put(a.edge(np.abs(d - reach - 9) - 2.5), 1, INK)
    for turn in range(4):
        q = TAU * turn / 4 + TAU / 8
        a.line([(x + (reach + 2) * np.cos(q), y + (reach + 2) * np.sin(q)), (x + (reach + 24) * np.cos(q), y + (reach + 24) * np.sin(q))], 8, 1, INK)


def agents(a, t):
    """HuntFlow: research agents feed the CV, the CV feeds the letters, and everything stops at a person."""
    k = min(a.w / 560, a.h / 330)
    first = [(-222 * k, y * k) for y in (-108, -36, 36, 108)]
    cv, third, you = (-72 * k, 0), [(64 * k, y * k) for y in (-92, 0, 92)], (206 * k, 0)
    stages = [(first, [cv], 0, .26), ([cv], third, .26, .52), (third, [you], .52, .76)]
    for sources, targets, start, end in stages:
        u = (t - start) / (end - start)
        for p in sources:
            for q in targets:
                a.line([p, q], 4, .5, PALE)
                if u > 0:
                    head, trail = along([p, q], ease(u))
                    a.line(trail, 6, .9, BLUE)
                    if u < 1:
                        a.disc(*head, 9 * k, 1, MANGO)
    for group, start in ((first, 0), ([cv], .26), (third, .52)):
        for x, y in group:
            on = t >= start
            a.disc(x, y, (27 if group is not first else 22) * k, 1, INK if on else PALE)
            a.disc(x, y, 8 * k, 1, MANGO if on else FAINT)
    waiting = t >= .76
    pulse = .5 + .5 * np.sin(TAU * t * 6)
    a.disc(*you, 52 * k, .14, FAINT)
    a.ring(*you, (56 + 5 * pulse * waiting) * k, 8, 1, MANGO if waiting else PALE)
    a.person(you[0], you[1] + 4 * k, 34 * k, 1, INK if waiting else BLUE)


def words(a, t):
    """NewsBot: words pull a sentence up or down, read from left to right."""
    pull = [.12, .3, -.22, .92, .2, -.5, .1, .62, -.3, .4]
    step = a.w * .88 / len(pull)
    a.put(a.edge(np.abs(a.y - a.h * .06) - 1.5), .6, BLUE)
    for i, value in enumerate(pull):
        x = (i - (len(pull) - 1) / 2) * step
        grown = ease((t - .05 - i * .05) / .12) * (1 - ease((t - .9) / .09))
        y = a.h * .06 - value * a.h * .4 * grown
        strong = abs(value) > .55
        colour = MANGO if strong else INK if value > 0 else BLUE
        a.put((np.abs(a.x - x) < step * .3) & (np.mod(a.x + a.pitch / 2, a.pitch * 2) < a.pitch) & ((a.y - a.h * .06) * (a.y - y) < 0), .7, MANGO if strong else PALE)
        a.box(x, y, step * .36, 13, 11, 1, colour)
        if 0 <= t - .05 - i * .05 < .06:
            a.ring(x, y, step * .52, 5, 1, MANGO)


def barbell(a, t):
    """RepForge: two reps, with the bar bending under the load."""
    lift = .5 - .5 * np.cos(TAU * t * 2)
    k = min(a.w / 560, a.h / 320)
    speed = np.sin(TAU * t * 2)
    y0 = (52 - 88 * lift) * k
    sag = lambda x: y0 + (abs(x) / (250 * k)) ** 2 * (16 + 14 * speed) * k
    a.line([(x, sag(x)) for x in np.linspace(-256 * k, 256 * k, 17)], 8 * k, 1, INK)
    for side in (-1, 1):
        for x, half, wide, colour in ((150, 92, 12, INK), (180, 74, 11, BLUE), (206, 54, 10, PALE), (229, 34, 9, MANGO)):
            a.box(side * x * k, sag(x * k), wide * k, half * k, 7 * k, 1, colour)
        a.box(side * 130 * k, sag(130 * k), 5 * k, 20 * k, 3, 1, MANGO)
    ticks = np.floor((a.x + a.w / 2) / (a.pitch * 3))
    level = 14 + 26 * np.abs(np.sin(ticks * 1.7)) * (.35 + .65 * (.5 + .5 * np.sin(TAU * t * 2 + ticks * .35)))
    a.put((a.h / 2 - 8 - a.y < level) & (a.y < a.h / 2 - 8) & (np.mod(a.x + a.w / 2, a.pitch * 3) < a.pitch), .8, BLUE)


def fans(a, t):
    """AWCC Controls: two fans move air across a chip."""
    k = min(a.w / 560, a.h / 330)
    stream = np.sin(a.y / 7.5) > .55
    dash = np.mod(a.x / a.w * 5 + np.sin(a.y * 1.3) * 2 - t * 3, 1) < .5
    a.put(stream & dash, .62, PALE)
    for side in (-1, 1):
        x, y = a.x - side * 172 * k, a.y
        r, q = np.hypot(x, y) / (104 * k), np.arctan2(y, x)
        a.put(a.edge((r - 1.06) * 104 * k), .14, FAINT)
        blade = np.mod((q * side + 1.5 * r) * 7 / TAU - t * 8, 1)
        on = (r < 1) & (r > .22) & (blade < .55)
        a.put(on, 1 - blade * .9, np.where(blade < .28, BLUE, PALE))
        a.disc(side * 172 * k, 0, 27 * k, 1, INK)
        a.disc(side * 172 * k, 0, 9 * k, 1, MANGO)
    a.box(0, 0, 58 * k, 58 * k, 10, .1, FAINT)
    for i in range(-2, 3):
        for dx, dy, w, h in ((i * 17, -56, 3, 9), (i * 17, 56, 3, 9), (-56, i * 17, 9, 3), (56, i * 17, 9, 3)):
            a.box(dx * k, dy * k, w * k, h * k, 1, 1, INK)
    a.frame(0, 0, 44 * k, 44 * k, 8, 7, 1, INK)
    a.box(0, 0, (22 + 3 * np.sin(TAU * t * 2)) * k, (22 + 3 * np.sin(TAU * t * 2)) * k, 5, 1, MANGO)


def blobs(a, t):
    """Portfolio: its three characters, wobbling, blinking and looking around."""
    k = min(a.w / 560, a.h / 330)
    for n, (x, y, size, petals, depth, body, face) in enumerate(((-176, 18, 82, 12, .07, BLUE, INK), (178, 34, 80, 5, .2, MANGO, INK), (2, -6, 128, 8, .09, PALE, INK))):
        p = TAU * t + n * 2.1
        dx, dy = (a.x - x * k) / (size * k), (a.y - (y + 7 * np.sin(p)) * k) / (size * k)
        r, q = np.hypot(dx, dy), np.arctan2(dy, dx)
        edge = 1 - depth + depth * np.sin(petals * q + p)
        a.put(a.edge((r - edge) * size * k), 1, body)
        a.put(a.edge((r - edge * .8) * size * k), .8, body)
        look, shut = .06 * np.sin(p), .86 < (t + n * .31) % 1 < .94
        for side in (-1, 1):
            ex, ey = dx - side * .29 - look, dy + .13
            a.put((np.abs(ex) < .14) & (np.abs(ey) < .045) if shut else (ex / .12) ** 2 + (ey / .23) ** 2 < 1, 1, face)
            if not shut:
                a.put(np.hypot(ex - .03, ey + .09) < .055, .0, FAINT)
        a.put((dy > .22) & (((dx - look) / .27) ** 2 + ((dy - .22) / .25) ** 2 < 1), 1, face)


def spiral(a, t, reach, squash, seeds):
    """A two-armed galaxy. Half a turn maps it onto itself, which closes the loop."""
    far, angle, jx, jy, glow = seeds
    radius = 16 + reach * far
    px = radius * np.cos(angle + np.pi * t) + jx
    py = radius * np.sin(angle + np.pi * t) * squash + jy
    c, r = ((px + a.w / 2) / a.pitch).astype(int), ((py + a.h / 2) / a.pitch).astype(int)
    ok = (c >= 0) & (c < a.x.shape[1]) & (r >= 0) & (r < a.x.shape[0])
    lum = np.zeros(a.x.shape)
    np.maximum.at(lum, (r[ok], c[ok]), glow[ok])
    hue = np.hypot(a.x, a.y / squash) / reach
    a.put(lum > 0, lum, np.where(hue < .3, INK, np.where(hue < .62, BLUE, PALE)))
    core = np.clip(1.25 - np.hypot(a.x, a.y / max(squash, .6)) / 44, 0, 1)
    a.put(core > .1, core, MANGO)


def planet(a, t, x, y, radius, seed):
    dx, dy = (a.x - x) / radius, (a.y - y) / radius
    d = np.hypot(dx, dy)
    a.put(d < 1.3, 0, FAINT)
    z = np.sqrt(np.clip(1 - d ** 2, 0, 1))
    lon, lat = np.arctan2(dx, z) + TAU * t, np.arcsin(np.clip(dy, -1, 1))
    stripe = np.sin(lat * (5 + seed % 4) + .7 * np.sin(2 * lon + seed)) + .7 * np.sin(lon * (1 + seed % 2) + seed) * np.cos(lat * 3)
    shade = np.clip(.45 + .55 * (.55 * dx + .55 * dy) + .28 * (stripe > .35), .3, 1)
    pair = ((BLUE, INK), (MANGO, INK), (PALE, BLUE))[seed % 3]
    a.put(a.edge((d - 1) * radius), shade, np.where(stripe > .35, pair[1], pair[0]))
    q = TAU * (t * (1 + seed % 2) + seed / 9)
    mx, my = 1.5 * np.cos(q), .5 * np.sin(q)
    moon = np.hypot(dx - mx, dy - my) < .17
    a.put(moon if np.sin(q) > 0 else moon & (d > 1), 1, INK if pair[0] == MANGO else MANGO)
    if seed % 4 == 1:
        ring = np.abs(np.hypot(dx * .62, dy * 2.3 - dx * .5) - 1) < .1
        a.put(ring & ((dy > dx * .2) | (d > 1)), .9, pair[1])


COACHES = ('Python', 'React', 'Java', 'Docker', 'Kotlin', 'SQL')


def coaches(a):
    """Centre x of every visible coach, with its name."""
    front = min(a.w * .36, 330)
    return [(front - 184 - 57 - i * 126, name) for i, name in enumerate(COACHES) if front - 184 - 114 - i * 126 > -a.w / 2 - 100]


def railway(a, t):
    """A train seen from the side. It stays put while the hills and sleepers go by."""
    ground, wx = a.h * .36, a.x + a.w / 2
    a.disc(a.w * .37, -a.h * .24, a.h * .13, .9, MANGO)
    for turns, base, height, size, tone in ((1, .1, .24, .5, FAINT), (2, .25, .15, .55, PALE)):
        s = TAU * (wx / a.w + turns * t)
        ridge = a.h * base - a.h * height * (.5 + .3 * np.sin(s * 2 + turns) + .2 * np.sin(s * 5 + 2))
        a.put((a.y > ridge) & (a.y < ground), size, tone)
    front = min(a.w * .36, 330)
    for k in range(16):
        age = (k / 16 + t * 4) % 1
        x, y = front - 31 - age * 330, ground - 106 - 52 * age ** .6 + 5 * np.sin(k * 2.4)
        a.put(a.edge(np.hypot(a.x - x, a.y - y) - 7 - 20 * age), .85 * (1 - age), BLUE)
    a.box(0, ground + 2, a.w, 2, 0, 1, INK)
    a.put((np.abs(a.y - ground - 10) < 4) & (np.mod(wx + t * 2304, 48) < 20), .8, BLUE)

    def box(x0, x1, y0, y1, r, colour, size=1):
        a.box(front + (x0 + x1) / 2, ground - (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, r, size, colour)

    beam = (a.x > front + 12) & (np.abs(ground - 48 - a.y) < 4 + (a.x - front) * .2)
    a.put(beam, .75 * np.exp(-(a.x - front) / 170), MANGO)
    box(-112, 0, 26, 68, 8, INK)
    for x in (-96, -60, -24):
        box(x, x + 6, 26, 68, 0, MANGO)
    for x0, x1, y0, y1, colour in ((-40, -22, 66, 90, INK), (-47, -15, 88, 101, MANGO), (-80, -58, 66, 81, BLUE), (-172, -112, 20, 94, BLUE),
                                   (-180, -104, 92, 104, INK), (-172, 6, 17, 28, INK), (0, 11, 34, 62, MANGO), (6, 26, 6, 18, INK)):
        box(x0, x1, y0, y1, 2, colour)
    box(-158, -126, 54, 82, 3, MANGO)
    wheels = [(front - 145, 17), (front - 95, 17), (front - 50, 17), (front - 8, 12)]
    for x, _ in coaches(a):
        a.box(x, ground - 50, 57, 33, 7, 1, INK)
        a.box(x, ground - 87, 61, 5, 4, 1, MANGO)
        for i in range(4):
            a.box(x - 41 + i * 27.3, ground - 66, 8.5, 9, 2, 1, MANGO if (i + int(x)) % 3 else PALE)
        a.box(x + 62, ground - 24, 6, 3, 0, 1, INK)
        wheels += [(x - 33, 12), (x + 33, 12)]
    for x, r in wheels:
        q = np.arctan2(a.y - ground + r, a.x - x)
        a.disc(x, ground - r, r * 1.1, 1, INK)
        a.put(a.edge(np.hypot(a.x - x, a.y - ground + r) - r * .72), np.where(np.cos(q * 4 - TAU * t * 16) > 0, 1, .3), PALE)
        a.disc(x, ground - r, r * .28, 1, MANGO)


def city(a, t, towers):
    """One tower per repository, as tall as its commit count, with windows switching on and off."""
    rng = np.random.default_rng(11)
    stars, blink = rng.random(a.x.shape), rng.random(a.x.shape)
    ground, step, top = a.h / 2 - 6, a.w / len(towers), max(towers)
    a.put(stars > .985, .35 + .5 * (.5 + .5 * np.sin(TAU * (t * 2 + blink))), PALE)
    a.disc(a.w * .4, -a.h * .3, a.h * .11, .9, MANGO)
    for i, value in enumerate(towers):
        x, half, tall = -a.w / 2 + (i + .5) * step, step * .29, max(9, value / top * a.h * .84)
        a.box(x + step * .09, ground - tall / 2 + 4, half, max(tall / 2 - 4, 2), 2, .8, PALE)
        a.box(x, ground - tall / 2, half, tall / 2, 3, 1, INK if i % 2 else BLUE)
        u, w = a.x - x + half, ground - a.y
        n, m = np.floor(u / (a.pitch * 3)), np.floor(w / (a.pitch * 4))
        window = (np.mod(u, a.pitch * 3) > a.pitch) & (np.mod(w, a.pitch * 4) > a.pitch * 2) & (w < tall - 11) & (w > 8) & (u > a.pitch) & (u < half * 2 - a.pitch)
        seed = np.mod(np.abs(np.sin(n * 12.9 + m * 78.2 + i * 37.7)) * 4375.5, 1)
        lit = np.mod(seed + t, 1) < .55
        a.put(window, np.where(lit, .95, .35), np.where(lit, MANGO, PALE))
        if value > top * .3:
            a.box(x, ground - tall - 11, 2, 11, 0, 1, INK)
            if np.mod(t * 4 + i * .3, 1) < .5:
                a.disc(x, ground - tall - 23, 5, 1, MANGO)
    a.box(0, ground + 3, a.w, 2, 0, 1, INK)

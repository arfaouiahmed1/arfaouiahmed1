"""Shaded ASCII scenes, one per project.

Each scene is a function of the grid and a time t in [0, 1) that returns brightness (0 to 1) and a
mask of cells to draw in white. Every motion completes whole cycles, so the loops have no seam.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

CELL_W, CELL_H = 6, 11.25
RAMP = np.array(list(' .,:;i1tfLCG08@'))
TAU = 2 * np.pi


class Grid:
    def __init__(self, cols, rows, focus, cell=(CELL_W, CELL_H)):
        self.cols, self.rows = cols, rows
        self.cw, self.ch = cell
        self.w, self.h = cols * self.cw, rows * self.ch
        self.cx, self.cy = focus * self.w, self.h / 2
        px, py = np.meshgrid((np.arange(cols) + .5) * self.cw, (np.arange(rows) + .5) * self.ch)
        self.x, self.y = px - self.cx, py - self.cy
        self.blank = np.zeros((rows, cols))

    def plot(self, lum, x, y, value):
        """Write point samples (pixels, relative to the focus), keeping the brightest per cell."""
        c = np.floor((np.asarray(x) + self.cx) / self.cw).astype(int)
        r = np.floor((np.asarray(y) + self.cy) / self.ch).astype(int)
        ok = (c >= 0) & (c < self.cols) & (r >= 0) & (r < self.rows)
        np.maximum.at(lum, (r[ok], c[ok]), np.broadcast_to(value, c.shape)[ok])


def stamp(g, chars, white, rows, x, y, lit=True):
    """Place literal text on the grid, centred on (x, y); '~' leaves the scene showing through."""
    top = int((y + g.cy) / g.ch - len(rows) / 2)
    for i, row in enumerate(rows):
        left = int((x + g.cx) / g.cw - len(row) / 2)
        for j, ch in enumerate(row):
            r, c = top + i, left + j
            if ch != '~' and 0 <= r < g.rows and 0 <= c < g.cols:
                chars[r, c] = ch
                white[r, c] = lit


# The Open Web Catcher agents, in working order, clockwise from the top left.
AGENTS = ('classify', 'landing', 'player', 'frames', 'provider', 'report')


def globe(g, t):
    """Agents take turns working on the web; the stream link appears once the frames are open."""
    R = g.h * .31
    d2 = (g.x ** 2 + g.y ** 2) / R ** 2
    on = d2 < 1
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    nx, ny = g.x / R, g.y / R
    tilt = .4
    yy, zz = ny * np.cos(tilt) - z * np.sin(tilt), ny * np.sin(tilt) + z * np.cos(tilt)
    lat, lon = np.arcsin(np.clip(yy, -1, 1)), np.arctan2(nx, zz) + t * TAU
    light = np.clip(-.55 * nx - .5 * ny + .67 * z, 0, 1)
    land = (np.sin(3 * lon + 1.3 * np.sin(2 * lat)) + np.sin(2 * lon - 4 * lat + 1) + .8 * np.sin(5 * lat + lon)) > .55
    lum = np.where(on, .1 + .22 * light, 0)
    lum = np.where(on & land, .3 + .7 * light, lum)
    web = (np.abs(np.mod(lon * 12 / TAU + .5, 1) - .5) * np.cos(lat) < .045) | (np.abs(np.mod(lat * 12 / TAU + .5, 1) - .5) < .06)
    lum = np.where(on & web, np.maximum(lum, .28 + .4 * light), lum)
    lum = np.where((d2 >= 1) & (d2 < 1.09), .1, lum)
    white, labels = np.zeros_like(on), []
    step = int(t * len(AGENTS))
    part = t * len(AGENTS) - step
    spots = [(g.h * .59 * np.cos(a), g.h * .44 * np.sin(a)) for a in np.radians([-120, -60, 0, 60, 120, 180])]
    for k, (name, (x, y)) in enumerate(zip(AGENTS, spots)):
        active = k == step
        if active:
            # A beam runs between the working agent and the globe.
            along = np.linspace(.18, 1 - R * .8 / np.hypot(x, y), 60)
            pulse = np.mod(along * 3 - part * 3, 1) < .5
            beam = g.blank.copy()
            g.plot(beam, x * (1 - along), y * (1 - along), np.where(pulse, 1, .4))
            lum = np.maximum(lum, beam)
            white |= beam > .9
        labels.append(([f'[ {name} ]' if active else f'  {name}  '], x, y, active))
    if step >= AGENTS.index('provider'):
        labels.append((['+----------+', '|  *.m3u8  |', '+----------+'], 0, 0))
    return lum, white, labels


def road(g, t):
    horizon = -g.h * .1
    depth = np.clip((g.y - horizon) / (g.h / 2 - horizon), 0, 1)
    ground = g.y > horizon
    z = 1 / np.maximum(depth, .02)
    bend = np.sin(TAU * t) * 150 * (1 - depth) ** 2
    x = g.x - bend
    half = 18 + 290 * depth
    u = x / half
    lane = np.mod(z * 1.6 + t * 12, 2) < 1
    lum = np.where(ground, np.where(lane, .2, .1), 0)
    lum = np.where(ground & (np.abs(u) < 1), .05 + .06 * depth, lum)
    kerb = ground & (np.abs(np.abs(u) - 1) < .09)
    lum = np.where(kerb, np.where(lane, .95, .4), lum)
    dash = ground & (np.abs(u) < .025 + .012) & lane
    lum = np.where(dash, .8, lum)
    # Sky: a forecast trace inside its uncertainty band, scrolling towards the viewer.
    s = (g.x + g.cx) / g.w
    mid = -g.h * .31 + g.h * .055 * (np.sin(TAU * (2 * s - t)) + .7 * np.sin(TAU * (5 * s - 2 * t)))
    band = g.h * (.035 + .075 * s)
    off = np.abs(g.y - mid)
    sky = ~ground
    lum = np.where(sky & (off < band), .16, lum)
    trace = sky & (off < CELL_H * .55)
    lum = np.where(trace, 1, lum)
    car = ['  _______________  ', '  |_____._._____|  ', ' ___   /|#|\\   ___ ', '|###|_/ |#| \\_|###|', '|###|=[=====]=|###|', "|###|  '---'  |###|"]
    car = [row.replace(' ', '~', 1) if row[0] == ' ' else row for row in car]
    return lum, kerb & lane & (depth > .5) | trace, [(car, -np.sin(TAU * t) * 46, g.h * .29)]


def radar(g, t):
    R = g.h * .46
    r, a = np.hypot(g.x, g.y) / R, np.arctan2(g.y, g.x)
    on = r < 1
    behind = np.mod(TAU * t - a, TAU)
    lum = np.where(on, .07 + .88 * np.exp(-behind * .8) * (.6 + .4 * r), 0)
    ring = np.abs(np.mod(r * 4 + .5, 1) - .5) < .055
    axis = (np.abs(g.x) < CELL_W * .5) | (np.abs(g.y) < CELL_H * .5)
    lum = np.where((r < 1.02) & (ring | axis), np.maximum(lum, .34), lum)
    white, labels = on & (behind < .05), []
    for k, (rad, ang, tag) in enumerate(((.62, .7, '[ok]'), (.8, 2.3, 'x'), (.45, 3.5, '[ok]'), (.72, 4.4, 'x'), (.84, 5.6, '[ok]'), (.3, 5.1, 'x'))):
        age = np.mod(TAU * t - ang, TAU)
        if age < 4.6:
            glow = np.exp(-(((g.x - R * rad * np.cos(ang)) / 13) ** 2 + ((g.y - R * rad * np.sin(ang)) / 13) ** 2)) * np.exp(-age * .5)
            lum = np.maximum(lum, glow)
            labels.append(([tag], R * rad * np.cos(ang), R * rad * np.sin(ang), tag != 'x'))
    return np.clip(lum, 0, 1), white, labels


def ripple(g, t):
    # Two signal sources whose waves combine into one surface.
    u, v = np.meshgrid(np.linspace(-1.9, 1.9, 900), np.linspace(-1.5, 1.6, 1100))
    d1, d2 = np.hypot(u + .75, v), np.hypot(u - .75, v)
    y = .3 * (np.cos(11 * d1 - TAU * 2 * t) * np.exp(-1.15 * d1) + np.cos(11 * d2 - TAU * 2 * t) * np.exp(-1.15 * d2))
    slope = np.gradient(y, axis=1) * 104 + np.gradient(y, axis=0) * 92
    tilt = .62
    py, pz = -y * np.cos(tilt) + v * np.sin(tilt) * -1, v * np.cos(tilt) + 3.4
    scale = g.h * 1.42 / pz
    shade = np.clip(.42 + y * 1.35 - slope * .55, .06, 1) * np.clip(1.25 - pz * .12, .3, 1)
    edge = np.clip((1.9 - np.abs(u)) * 3, 0, 1)
    c = np.floor((u * scale + g.cx) / CELL_W).astype(int)
    r = np.floor((py * scale + g.cy + g.h * .02) / CELL_H).astype(int)
    order = np.argsort(-pz.ravel(), kind='stable')  # far to near, so near points win
    c, r, shade = c.ravel()[order], r.ravel()[order], (shade * edge).ravel()[order]
    ok = (c >= 0) & (c < g.cols) & (r >= 0) & (r < g.rows)
    lum = g.blank.copy()
    lum[r[ok], c[ok]] = shade[ok]
    return lum, lum > .93, None


def field(g, t):
    horizon = -g.h * .2
    depth = np.clip((g.y - horizon) / (g.h / 2 - horizon), 0, 1)
    ground = g.y > horizon
    z = 1 / np.maximum(depth, .03)
    u = g.x / (26 + 235 * depth)
    sway = .05 * np.sin(TAU * (t * 2) + z * 1.3)
    row = np.abs(np.mod(u * 1.7 + sway, 1) - .5)
    v = np.mod(z * 2.2 + t * 6, 1)
    crop = row < .27
    lum = np.where(ground, .07, 0)
    lum = np.where(ground & crop, .3 + .55 * (1 - row / .27) * (.45 + .55 * (v < .6)) * (.45 + .55 * depth), lum)
    s = (g.x + g.cx) / g.w * TAU
    hill = horizon - g.h * (.05 + .035 * np.sin(2 * s + 1) + .02 * np.sin(5 * s))
    lum = np.where((g.y > hill) & ~ground, .13, lum)
    # The drone sweeps the rows with a cone of light.
    dx, dy = np.sin(TAU * t) * g.h * .42, -g.h * .33 + np.sin(TAU * 2 * t) * 7
    fall = (g.y - dy) / (g.h * .8)
    cone = (fall > .06) & (np.abs(g.x - dx) < fall * g.h * .34)
    lum = np.where(cone & ground, np.clip(lum * 1.75 + .08, 0, 1), np.where(cone, np.maximum(lum, .1), lum))
    drone = ['--(o)--~~~--(o)--', '~~~~\\_[###]_/~~~~', "~~~~~'  \"  '~~~~~"]
    box = ['+--     --+', '|~~~~~~~~~|', '~~~~~~~~~~~', '|~~~~~~~~~|', '+-- leaf -+']
    return np.clip(lum, 0, 1), cone & ground & (lum > .92), [(drone, dx, dy), ([r.replace(' ', '~') if i == 0 else r for i, r in enumerate(box)], dx, g.h * .2)]


_tape = {}


def ticker(g, t):
    size = int(g.h * .52)
    if size not in _tape:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
        words = 'NEWS + SOURCES + '
        width = int(font.getlength(words))
        image = Image.new('L', (width, int(size * 1.3)))
        ImageDraw.Draw(image).text((0, 0), words, 255, font)
        _tape[size] = np.asarray(image) / 255
    tape = _tape[size]
    # Giant type printed on a waving ribbon.
    px = g.x + g.cx
    phase = TAU * (px / 620 - t)
    lift = np.sin(phase) * g.h * .09
    fold = np.cos(phase)
    ty = g.y - lift + tape.shape[0] / 2
    tx = np.mod(px + t * tape.shape[1], tape.shape[1]).astype(int)
    inside = (ty >= 0) & (ty < tape.shape[0])
    ink = np.where(inside, tape[np.clip(ty, 0, tape.shape[0] - 1).astype(int), tx], 0)
    paper = np.where(inside, .1 + .07 * fold, 0)
    lum = np.where(ink > .4, .72 + .28 * fold, paper)
    edge = np.abs(np.abs(g.y - lift) - tape.shape[0] / 2) < CELL_H * .55
    return np.where(edge, .5, lum), (ink > .4) & (fold > .75), None


def voice(g, t):
    """A spectrogram as a range of ridges, each hiding what stands behind it."""
    lum, white = g.blank.copy(), np.zeros_like(g.x, bool)
    s = g.x / (g.h * 1.05)
    count = 9
    for k in range(count):
        near = (k + 1) / count
        phase = TAU * t + k * .8
        energy = sum(a * np.exp(-((s - c - .07 * np.sin(phase + n)) / w) ** 2) * (.55 + .45 * np.sin(phase * 1 + n * 2.1))
                     for n, (a, c, w) in enumerate(((1, -.42, .13), (.8, -.1, .1), (.95, .2, .09), (.5, .5, .12))))
        buzz = .05 * np.sin(s * 45 + k * 2) * energy
        top = g.h * (-.27 + .7 * near) - g.h * .27 * (energy + buzz)
        shown = np.abs(s) < .72 + .14 * near
        below = shown & (g.y > top)
        lum = np.where(below, np.clip(.02 + .16 * energy, 0, .2), lum)
        white &= ~below
        line = shown & (np.abs(g.y - top) < CELL_H * (.55 + .3 * energy))
        lum = np.where(line, np.clip(.34 + .75 * energy * (.6 + .4 * near), 0, 1), lum)
        white |= line & (energy > .82)
    return lum, white, None


def blobs(g, t):
    """The three characters from the portfolio, wobbling, blinking and glancing around."""
    lum, white = g.blank.copy(), np.zeros_like(g.x, bool)
    trio = ((-.62, .06, .28, 11, .06), (0, -.02, .43, 8, .09), (.64, .08, .28, 5, .15))
    for k, (x, y, size, petals, depth) in enumerate(trio if g.w > 1.8 * g.h else trio[1:2]):
        phase = TAU * t + k * 2.1
        dx = g.x - x * g.h
        dy = g.y - g.h * (y + .035 * np.sin(phase))
        r, a = np.hypot(dx, dy) / (size * g.h), np.arctan2(dy, dx)
        edge = 1 + depth * np.sin(petals * a + phase) - depth
        q = r / edge
        dome = np.sqrt(np.clip(1 - q ** 2, 0, 1))
        light = np.clip(.62 * dome - .42 * dx / (size * g.h) - .5 * dy / (size * g.h) + .34, .4, .86)
        on = q < 1
        lum = np.where(on, np.where(q > .8, light * .5, light * .85), lum)
        look, shut = .07 * np.sin(phase), .86 < (t + k * .31) % 1 < .95
        for side in (-1, 1):
            ex, ey = dx / (size * g.h) - side * .3 - look, dy / (size * g.h) + .14
            eye = (np.abs(ex) < .15) & (np.abs(ey) < .06) if shut else (ex / .16) ** 2 + (ey / .27) ** 2 < 1
            lum = np.where(eye, 0, lum)
            glint = (np.hypot(ex - .04, ey + .09) < .07) & (not shut)
            lum = np.where(glint, 1, lum)
            white |= glint
        mx, my = dx / (size * g.h) - look, dy / (size * g.h) - .28
        mouth = (my > 0) & ((mx / .3) ** 2 + (my / .27) ** 2 < 1)
        lum = np.where(mouth, 0, lum)
    return lum, white, None


def railway(g, t):
    """A train seen from the side. It stays centred while the hills, poles and sleepers go by."""
    wx, ground = g.x + g.cx, g.h * .38
    lum, white, stamps = g.blank.copy(), np.zeros_like(g.x, bool), []
    stars = np.random.default_rng(4).random(g.x.shape)
    lum = np.where((stars > .985) & (g.y < 0), .12 + .3 * (stars * 1000 % 1), lum)
    moon = np.hypot(g.x - g.w * .36, g.y + g.h * .3) / (g.h * .13)
    lum = np.where(moon < 1, .55 + .4 * np.sqrt(np.clip(1 - moon ** 2, 0, 1)) - .25 * (np.sin(g.x * .22) * np.sin(g.y * .3) > .4), lum)
    # Hills repeat exactly once across the scene per loop, and the nearer range moves faster.
    for turns, base, height, shade in ((1, .12, .2, .1), (2, .26, .13, .2)):
        s = TAU * (wx / g.w + turns * t)
        ridge = g.h * base - g.h * height * (.5 + .3 * np.sin(s * 2 + turns) + .2 * np.sin(s * 5 + 2))
        lum = np.where((g.y > ridge) & (g.y < ground), shade - .07 * (g.y > ridge + g.ch), lum)
        lum = np.where(np.abs(g.y - ridge) < g.ch * .5, shade + .16, lum)
    # Smoke leaves the chimney and thins out as it drifts back.
    front = min(g.w * .36, 330)
    for k in range(16):
        age = (k / 16 + t * 4) % 1
        px, py = front - 30 - age * 330, ground - 104 - 55 * age ** .6 + 5 * np.sin(k * 2.4)
        puff = np.hypot(g.x - px, (g.y - py) * 1.2) / (8 + 26 * age)
        lum = np.maximum(lum, np.where(puff < 1, (1 - puff ** 2) * .75 * (1 - age), 0))
    lum = np.where(np.abs(g.y - ground) < g.ch * .5, .62, lum)
    sleeper = np.mod(wx + t * 48 * 48, 48) < 20
    lum = np.where((np.abs(g.y - ground - g.ch) < g.ch * .5) & sleeper, .3, lum)

    def box(x0, x1, y0, y1):
        return (g.x >= x0) & (g.x < x1) & (g.y >= ground - y1) & (g.y < ground - y0)

    # Locomotive: boiler, chimney, dome, cab and cowcatcher.
    boiler = box(front - 112, front, 26, 66)
    lum = np.where(boiler, .25 + .65 * np.sin(np.pi * np.clip((ground - g.y - 22) / 48, 0, 1)) ** 1.5, lum)
    lum = np.where(boiler & (np.mod(g.x - front, 36) < 6), .95, lum)
    for x0, x1, y0, y1, v in ((-40, -22, 66, 88, .7), (-46, -16, 88, 100, .95), (-78, -58, 66, 80, .8), (-170, -112, 22, 92, .3),
                              (-178, -104, 92, 103, .9), (-170, 6, 18, 28, .6), (0, 12, 32, 62, .9), (6, 26, 6, 18, .7)):
        lum = np.where(box(front + x0, front + x1, y0, y1), v, lum)
    window = box(front - 158, front - 126, 52, 80)
    lum, white = np.where(window, 1, lum), white | window
    beam = (g.x > front + 12) & (np.abs(ground - 48 - g.y) < 5 + (g.x - front) * .2)
    lum = np.where(beam & (lum < .5), np.maximum(lum, .5 * np.exp(-(g.x - front) / 170)), lum)
    # Coaches carry the stack.
    x1, wheels = front - 184, [(front - 145, 17), (front - 95, 17), (front - 50, 17), (front - 8, 12)]
    for name in ('PYTHON', 'REACT', 'JAVA', 'DOCKER', 'KOTLIN', 'SQL'):
        x0 = x1 - 114
        if x0 < -g.cx - 114:
            break
        lum = np.where(box(x0, x1, 18, 82), .24, lum)
        lum = np.where(box(x0, x1, 18, 26) | box(x0, x0 + 4, 18, 82) | box(x1 - 4, x1, 18, 82), .55, lum)
        lum = np.where(box(x0 - 4, x1 + 4, 82, 93), .85, lum)
        lit = box(x0, x1, 54, 74) & (np.mod(g.x - x0, 28.5) > 7) & (np.mod(g.x - x0, 28.5) < 24)
        lum, white = np.where(lit, 1, lum), white | lit
        lum = np.where(box(x1, x1 + 12, 20, 30), .5, lum)
        stamps.append(([f' {" ".join(name)} '], (x0 + x1) / 2, ground - 38))
        wheels += [(x0 + 24, 12), (x1 - 24, 12)]
        x1 = x0 - 12
    for x, r in wheels:
        d, a = np.hypot(g.x - x, g.y - ground + r) / r, np.arctan2(g.y - ground + r, g.x - x)
        spokes = np.cos(a * 4 - TAU * t * 16) > .2
        lum = np.where(d < 1.1, np.where(d > .68, .95, np.where(spokes, .75, .12)), lum)
        white &= d >= 1.1
    return np.clip(lum, 0, 1), white, [s for s in stamps if abs(s[1]) < g.cx - 26]


def galaxy(g, t, reach, squash, arms):
    """Brightness of a two-armed spiral. Half a turn maps it onto itself, which closes the loop."""
    far, angle, jx, jy, glow = arms
    radius = 14 + reach * far
    lum = g.blank.copy()
    g.plot(lum, radius * np.cos(angle + np.pi * t) + jx, radius * np.sin(angle + np.pi * t) * squash + jy, glow)
    core = np.hypot(g.x, g.y / max(squash, .55)) / 46
    return np.maximum(lum, np.clip(1.15 - core, 0, 1))


def planet(g, t, x, y, radius, seed):
    """A banded ball turning on its axis with one moon. Returns brightness and the cells it covers."""
    dx, dy = (g.x - x) / radius, (g.y - y) / radius
    d2 = dx ** 2 + dy ** 2
    on = d2 < 1
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    lon, lat = np.arctan2(dx, z) + TAU * t, np.arcsin(np.clip(dy, -1, 1))
    bands = .62 + .2 * np.sin(lat * (5 + seed % 4) + .6 * np.sin(2 * lon + seed)) + .22 * (np.sin(lon * (1 + seed % 2) + seed) * np.cos(lat * 3 + seed) > .35)
    lum = np.where(on, np.clip((.16 + .95 * np.clip(-.5 * dx - .5 * dy + .68 * z, 0, 1)) * bands, .1, 1), 0)
    a = TAU * (t * (1 + seed % 2) + seed / 9)
    mx, my, front = np.cos(a) * 1.5, np.sin(a) * .5, np.sin(a) > 0
    moon = np.hypot(dx - mx, dy - my) < .17
    moon = moon if front else moon & ~on
    return np.where(moon, 1, lum), on | moon


def render(scene, cols, rows, focus, frames, veil=None, cell=(CELL_W, CELL_H)):
    """Yield (characters, shade level 0 to 3) grids for each frame. Level 3 is white."""
    g = Grid(cols, rows, focus, cell)
    shade = np.ones((rows, cols)) if veil is None else veil(np.arange(cols) / cols)[None, :].repeat(rows, 0)
    for f in range(frames):
        lum, white, stamps = scene(g, f / frames)
        lum = np.clip(lum, 0, 1) * shade
        chars = characters(lum)
        level = np.where(white & (shade > .6), 3, np.where(lum < .3, 0, np.where(lum < .62, 1, 2)))
        lit = np.zeros((rows, cols), bool)
        for item in stamps or []:
            before = chars.copy()
            stamp(g, chars, lit, *item)
            level = np.where(lit, 3, np.where(before != chars, 2, level))
        yield chars, level


def characters(lum):
    return RAMP[np.minimum((lum * len(RAMP)).astype(int), len(RAMP) - 1)]

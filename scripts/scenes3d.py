"""Shaded ASCII scenes, one per project.

Each scene is a function of the grid and a time t in [0, 1) that returns brightness (0 to 1) and a
mask of cells to draw in white. Every motion completes whole cycles, so the loops have no seam.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

CELL_W, CELL_H = 6, 11
RAMP = np.array(list(' .,:;i1tfLCG08@'))
TAU = 2 * np.pi


class Grid:
    def __init__(self, cols, rows, focus):
        self.cols, self.rows = cols, rows
        self.w, self.h = cols * CELL_W, rows * CELL_H
        self.cx, self.cy = focus * self.w, self.h / 2
        px, py = np.meshgrid((np.arange(cols) + .5) * CELL_W, (np.arange(rows) + .5) * CELL_H)
        self.x, self.y = px - self.cx, py - self.cy
        self.blank = np.zeros((rows, cols))

    def plot(self, lum, x, y, value):
        """Write point samples (pixels, relative to the focus), keeping the brightest per cell."""
        c = np.floor((np.asarray(x) + self.cx) / CELL_W).astype(int)
        r = np.floor((np.asarray(y) + self.cy) / CELL_H).astype(int)
        ok = (c >= 0) & (c < self.cols) & (r >= 0) & (r < self.rows)
        np.maximum.at(lum, (r[ok], c[ok]), np.broadcast_to(value, c.shape)[ok])


def stamp(g, chars, white, rows, x, y, lit=True):
    """Place literal text on the grid, centred on (x, y); '~' leaves the scene showing through."""
    top = int((y + g.cy) / CELL_H - len(rows) / 2)
    for i, row in enumerate(rows):
        left = int((x + g.cx) / CELL_W - len(row) / 2)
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


def render(scene, cols, rows, focus, frames, veil):
    """Return, per frame, four character grids: dim, mid, bright and white."""
    g = Grid(cols, rows, focus)
    shade = np.ones((rows, cols)) if veil is None else veil(np.arange(cols) / cols)[None, :].repeat(rows, 0)
    out = []
    for f in range(frames):
        lum, white, stamps = scene(g, f / frames)
        lum = np.clip(lum, 0, 1) * shade
        chars = RAMP[np.minimum((lum * len(RAMP)).astype(int), len(RAMP) - 1)]
        white = white & (shade > .6)
        level = np.where(white, 3, np.where(lum < .3, 0, np.where(lum < .62, 1, 2)))
        lit = np.zeros((rows, cols), bool)
        for item in stamps or []:
            before = chars.copy()
            stamp(g, chars, lit, *item)
            level = np.where(lit, 3, np.where(before != chars, 2, level))
        out.append([[''.join(row).rstrip() for row in np.where(level == k, chars, ' ')] for k in range(4)])
    return out


def planet(seed, cols=11, rows=6):
    """A small shaded ball with bands, for the galaxy."""
    out = []
    for r in range(rows):
        row = ''
        for c in range(cols):
            x, y = (c + .5) / cols * 2 - 1, (r + .5) / rows * 2 - 1
            d = x * x + y * y
            light = max(0, -.5 * x - .55 * y + .67 * max(0, 1 - d) ** .5)
            band = .75 + .25 * np.sin(y * (4 + seed % 4) + x * (seed % 3) + seed)
            row += RAMP[2 + int(min(.99, light * band) * (len(RAMP) - 2))] if d < 1 else ' '
        out.append(row)
    return out

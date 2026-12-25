"""A small halftone renderer: pictures made of dots on a grid, saved as animated WebP.

Coordinates are layout units. An Art holds one dot per grid cell, with a size from 0 to 1 and a colour.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
SCALE = 4 / 3  # image pixels per layout unit
TAU = 2 * np.pi
FAINT, PALE, BLUE, INK, MANGO = range(5)

# The two themes of the portfolio site.
THEMES = {
    'day': {'paper': '#f5eddc', 'panel': '#ecdfc6', 'text': '#19324f', 'soft': '#47596d', 'chip': '#e0d3b7', 'plate': '#fffaf0',
            'dots': ('#d9caa8', '#8fabc6', '#3f6593', '#19324f', '#d5a64b')},
    'night': {'paper': '#0f2034', 'panel': '#152a43', 'text': '#ecf1fa', 'soft': '#a9bbcf', 'chip': '#23405f', 'plate': '#ecf1fa',
              'dots': ('#28425f', '#3f6593', '#94b2cc', '#ecf1fa', '#d5a64b')},
}


def rgb(colour):
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


@lru_cache(None)
def font(size, weight=500, width=100):
    face = ImageFont.truetype(str(HERE / 'fonts/GoogleSansFlex.ttf'), size * SCALE)
    face.set_variation_by_axes([width, weight])
    return face


@lru_cache(None)
def dot_atlas(cell, steps=12):
    """One antialiased dot per size step. A full dot slightly overlaps its cell, so solid areas read as solid."""
    big, out = cell * 8, []
    axis = np.arange(big) + .5 - big / 2
    distance = np.hypot(*np.meshgrid(axis, axis))
    for i in range(steps + 1):
        disc = (distance < i / steps * big * .56).astype(float)
        out.append(disc.reshape(cell, 8, cell, 8).mean((1, 3)))
    return np.round(np.array(out) * 5) / 5  # few shades, so the files stay small


class Art:
    def __init__(self, width, height, pitch=4.5, ground=.24):
        self.cell = round(pitch * SCALE)
        self.pitch = self.cell / SCALE
        cols, rows = int(width / self.pitch), int(height / self.pitch)
        self.w, self.h = cols * self.pitch, rows * self.pitch
        self.x, self.y = np.meshgrid((np.arange(cols) + .5) * self.pitch - self.w / 2, (np.arange(rows) + .5) * self.pitch - self.h / 2)
        self.v, self.c = np.full(self.x.shape, float(ground)), np.zeros(self.x.shape, int)
        self.tint = None  # optional colour per dot, used by the portrait

    def put(self, cover, size, colour):
        """Lay dots over what is there. cover is 0 to 1, or a boolean mask."""
        a = np.asarray(cover, float)
        self.c = np.where(a > .35, colour, self.c)
        self.v = self.v * (1 - a) + np.asarray(size) * a

    def edge(self, distance):
        return np.clip(.5 - distance / self.pitch, 0, 1)

    def disc(self, x, y, r, size=1, colour=INK):
        self.put(self.edge(np.hypot(self.x - x, self.y - y) - r), size, colour)

    def ring(self, x, y, r, thick, size=1, colour=INK):
        self.put(self.edge(np.abs(np.hypot(self.x - x, self.y - y) - r) - thick / 2), size, colour)

    def box_distance(self, x, y, half_w, half_h, r=0):
        dx, dy = np.abs(self.x - x) - half_w + r, np.abs(self.y - y) - half_h + r
        return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r

    def box(self, x, y, half_w, half_h, r=0, size=1, colour=INK):
        self.put(self.edge(self.box_distance(x, y, half_w, half_h, r)), size, colour)

    def frame(self, x, y, half_w, half_h, r, thick, size=1, colour=INK):
        self.put(self.edge(np.abs(self.box_distance(x, y, half_w, half_h, r)) - thick / 2), size, colour)

    def line(self, points, thick, size=1, colour=INK):
        best = np.full(self.x.shape, 1e9)
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            dx, dy = x1 - x0, y1 - y0
            u = np.clip(((self.x - x0) * dx + (self.y - y0) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            best = np.minimum(best, np.hypot(self.x - x0 - u * dx, self.y - y0 - u * dy))
        self.put(self.edge(best - thick / 2), size, colour)

    def person(self, x, y, s, size=1, colour=INK):
        self.disc(x, y - s * .55, s * .42, size, colour)
        body = np.maximum(np.hypot(self.x - x, (self.y - y - s * .85) * .95) - s * .8, self.y - y - s * .75)
        self.put(self.edge(body), size, colour)

    def draw(self, image, theme, left, top):
        """Draw the dots onto a pixel array with the top left corner at (left, top) in layout units."""
        atlas = dot_atlas(self.cell)
        step = np.round(np.clip(self.v, 0, 1) * (len(atlas) - 1)).astype(int)
        rows, cols = step.shape
        n = self.cell
        ink = atlas[step].transpose(0, 2, 1, 3).reshape(rows * n, cols * n, 1)
        colour = np.array([rgb(c) for c in THEMES[theme]['dots']])[self.c]
        if self.tint is not None:
            colour = np.where(np.isnan(self.tint), colour, self.tint)
        colour = colour.repeat(n, 0).repeat(n, 1)
        x, y = round(left * SCALE), round(top * SCALE)
        area = image[y:y + rows * n, x:x + cols * n]
        ink, colour = ink[:area.shape[0], :area.shape[1]], colour[:area.shape[0], :area.shape[1]]
        area[:] = area * (1 - ink) + colour * ink


class Sheet:
    """The still parts: a background below the dots, and labels above them."""

    def __init__(self, width, height, theme):
        self.width, self.height, self.theme, self.look = width, height, theme, THEMES[theme]
        size = round(width * SCALE), round(height * SCALE)
        self.back = Image.new('RGB', size, self.look['paper'])
        self.front = Image.new('RGBA', size, (*rgb(self.look['paper']), 0))
        corner = Image.new('L', (size[0] * 2, size[1] * 2))
        ImageDraw.Draw(corner).rounded_rectangle([0, 0, size[0] * 2 - 1, size[1] * 2 - 1], 28 * SCALE * 2, fill=255)
        self.corner = np.asarray(corner.resize(size, Image.LANCZOS))

    def text(self, x, y, value, size, weight=500, width=100, fill='text', anchor='ls', above=False, halo=None):
        draw = ImageDraw.Draw(self.front if above else self.back)
        colour = self.look.get(fill, fill)
        draw.text((x * SCALE, y * SCALE), value, colour, font(size, weight, width), anchor=anchor,
                  stroke_width=round(4 * SCALE) if halo else 0, stroke_fill=self.look.get(halo, halo))

    def rect(self, x, y, w, h, r, fill, above=False, outline=None):
        """A smooth rounded rectangle."""
        k = 4
        image = Image.new('L', (round(w * SCALE * k), round(h * SCALE * k)))
        ImageDraw.Draw(image).rounded_rectangle([0, 0, image.width - 1, image.height - 1], r * SCALE * k, fill=255)
        mask = image.resize((round(w * SCALE), round(h * SCALE)), Image.LANCZOS)
        (self.front if above else self.back).paste(Image.new('RGB', mask.size, self.look.get(fill, fill)), (round(x * SCALE), round(y * SCALE)), mask)

    def chips(self, x, y, items, limit, size=16):
        """Pills in a row, wrapping at limit. Returns the bottom edge."""
        left = x
        for item in items:
            w = font(size, 600).getlength(item) / SCALE + 26
            if left + w > limit:
                left, y = x, y + size + 24
            self.rect(left, y, w, size + 17, (size + 17) / 2, 'chip')
            self.text(left + w / 2, y + (size + 17) / 2, item, size, 600, anchor='mm')
            left += w + 9
        return y + size + 17

    def paste(self, image, x, y):
        self.back.paste(image, (round(x * SCALE), round(y * SCALE)), image)

    def frames(self, pictures):
        """Yield finished pixels. pictures yields lists of (art, left, top) for each frame."""
        back = np.asarray(self.back).astype(float)
        front = np.asarray(self.front).astype(float)
        cover = front[..., 3:] / 255
        labelled = cover.any()
        for arts in pictures:
            image = back.copy()
            for art, left, top in arts:
                art.draw(image, self.theme, left, top)
            if labelled:
                image = image * (1 - cover) + front[..., :3] * cover
            yield np.dstack([np.clip(image, 0, 255).astype(np.uint8), self.corner])


def save(path, frames, fps, still):
    images = [Image.fromarray(f, 'RGBA') for f in frames]
    options = {'lossless': True, 'quality': 80, 'method': 4}
    images[0].save(f'{path}.webp', save_all=True, append_images=images[1:], duration=round(1000 / fps), loop=0,
                   kmin=999, kmax=1000, **options)  # one full frame, then only what changed
    images[still % len(images)].save(f'{path}-still.webp', **options)

"""Draw character grids to pixels and save them as animated WebP.

The browser only decodes an image this way. As SVG, the same graphics needed thousands of text
elements laid out on every frame, which slowed the whole page down.
"""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
SCALE = 4 / 3  # image pixels per layout unit


def rgb(colour):
    return np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)])


@lru_cache
def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size * SCALE)


@lru_cache
def atlas(width, height):
    """Every printable ASCII character, drawn once at the given cell size."""
    face = ImageFont.truetype(FONT, width / .602)
    glyphs = np.zeros((95, height, width))
    for i in range(95):
        cell = Image.new('L', (width, height))
        ImageDraw.Draw(cell).text((0, height * .8), chr(32 + i), 255, face, anchor='ls')
        glyphs[i] = np.asarray(cell) / 255
    return np.round(glyphs * 4) / 4  # few distinct shades keep the files small


def blit(image, chars, level, shades, x, y, cell=(8, 15)):
    """Draw a character grid onto an image array, with its top left corner at pixel (x, y)."""
    width, height = cell
    index = np.vectorize(ord)(chars) - 32
    rows, cols = index.shape
    ink = atlas(width, height)[index].transpose(0, 2, 1, 3).reshape(rows * height, cols * width, 1)
    colour = shades[level].repeat(height, 0).repeat(width, 1)
    area = image[y:y + rows * height, x:x + cols * width]
    area[:] = area * (1 - ink) + colour * ink


class Sheet:
    """A still image in layout units, used as the base of every frame."""

    def __init__(self, width, height, background):
        self.image = Image.new('RGB', (round(width * SCALE), round(height * SCALE)), background)
        self.draw = ImageDraw.Draw(self.image)

    def text(self, x, y, value, fill, size, bold=False, anchor='ls', halo=None):
        self.draw.text((x * SCALE, y * SCALE), value, fill, font(size, bold), anchor=anchor,
                       stroke_width=3 if halo else 0, stroke_fill=halo)

    def array(self):
        return np.asarray(self.image).astype(float)


def save(path, frames, fps, still=0):
    """Write path.webp, plus path-still.webp for readers who ask for reduced motion."""
    images = [Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)) for f in frames]
    options = {'lossless': True, 'quality': 90, 'method': 5}
    images[0].save(f'{path}.webp', save_all=True, append_images=images[1:], duration=round(1000 / fps), loop=0, **options)
    images[still].save(f'{path}-still.webp', **options)

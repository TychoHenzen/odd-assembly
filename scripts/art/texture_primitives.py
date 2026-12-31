"""Deterministic 16x16 texture drawing helpers."""
import random
from PIL import Image, ImageDraw

SIZE = 16


def shade(color, change):
    return tuple(max(0, min(255, part + change)) for part in color)


def canvas(color=None, noise=6, seed=1):
    """A block face with a little grain, or an empty item when there is no color."""
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    if color:
        rng = random.Random(seed)
        for x in range(SIZE):
            for y in range(SIZE):
                image.putpixel((x, y), shade(color, rng.randint(-noise, noise)) + (255,))
    return image, ImageDraw.Draw(image)


def bevel(draw, box, color, step=28):
    """A raised plate: light from the top left."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=color)
    draw.line((x0, y0, x1, y0), fill=shade(color, step))
    draw.line((x0, y0, x0, y1), fill=shade(color, step))
    draw.line((x0, y1, x1, y1), fill=shade(color, -step))
    draw.line((x1, y0, x1, y1), fill=shade(color, -step))

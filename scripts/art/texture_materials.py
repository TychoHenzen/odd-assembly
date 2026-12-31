"""Deterministic 16x16 texture drawing helpers."""
from texture_primitives import bevel, canvas, shade

def wool():
    """Glass wool: a tuft of pale fibres."""
    image, draw = canvas()
    for x1, y1, x2, y2 in ((2, 12, 12, 3), (3, 13, 13, 5), (1, 9, 10, 2), (4, 14, 14, 8), (2, 6, 8, 2)):
        draw.line((x1, y1, x2, y2), fill=(214, 238, 244))
    for x, y in ((6, 8), (9, 6), (5, 11), (11, 9)):
        draw.point((x, y), fill=(150, 188, 204))
    return image


def fibre():
    """Plant fibre: a green twisted bundle tied in the middle."""
    image, draw = canvas()
    for offset in (-2, 0, 2):
        draw.line((3 + offset, 2, 8 + offset // 2, 8), fill=(96, 150, 62))
        draw.line((8 + offset // 2, 8, 12 + offset, 14), fill=(120, 172, 74))
    draw.rectangle((5, 7, 10, 9), fill=(168, 128, 70), outline=(110, 80, 40))
    return image


def crust():
    """Salt crust: a white slab with a rough edge."""
    image, draw = canvas()
    draw.polygon(((2, 5), (7, 3), (13, 5), (14, 11), (8, 13), (3, 11)), fill=(232, 232, 226), outline=(150, 150, 146))
    draw.line((4, 7, 7, 6), fill=(255, 255, 255))
    draw.line((8, 10, 12, 9), fill=(190, 190, 184))
    draw.point((6, 10), fill=(170, 170, 166))
    return image


def sheet():
    """Carbon sheet: a thin black plate with a sheen."""
    image, draw = canvas()
    bevel(draw, (2, 4, 13, 12), (46, 48, 54))
    draw.line((4, 6, 10, 6), fill=(110, 116, 128))
    draw.line((4, 8, 7, 8), fill=(80, 86, 96))
    return image


def casing_plate(metal, quenched):
    """A metal casing plate, first heated with lava and then quenched by a washing fan."""
    image, draw = canvas()
    bevel(draw, (2, 3, 13, 12), metal)
    hot = (244, 104, 32)
    if quenched:
        draw.rectangle((3, 4, 12, 11), outline=(74, 124, 160))
        draw.line((4, 5, 11, 5), fill=(178, 220, 244))
        draw.point((5, 7), fill=(214, 240, 255))
        draw.point((10, 9), fill=(214, 240, 255))
        return image
    draw.line((3, 5, 12, 5), fill=hot, width=2)
    draw.line((5, 6, 5, 10), fill=shade(hot, 18), width=2)
    draw.line((10, 6, 10, 11), fill=shade(hot, -18), width=2)
    return image


def slug():
    """A slug of charcoal, baked hard on a campfire."""
    image, draw = canvas()
    bevel(draw, (3, 5, 12, 11), (52, 50, 54))
    draw.line((4, 6, 11, 6), fill=(92, 88, 96))
    draw.point((5, 9), fill=(150, 80, 40))
    draw.point((10, 8), fill=(150, 80, 40))
    return image


def sawdust():
    """A pinch of wood dust, brown from the smoke."""
    image, draw = canvas()
    for row, (left, right) in enumerate(((7, 8), (6, 9), (5, 10), (4, 11), (3, 12))):
        draw.line((left, 6 + row, right, 6 + row), fill=(150 - 8 * row, 110 - 6 * row, 70 - 4 * row))
    draw.line((6, 6, 9, 6), fill=(190, 150, 100))
    return image

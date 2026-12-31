"""Deterministic 16x16 texture drawing helpers."""
from texture_primitives import bevel, canvas

def tempered_rod():
    """An aluminium rod with the blue-grey sheen of tempered metal."""
    image, draw = canvas()
    draw.line((3, 12, 12, 3), fill=(120, 140, 170), width=3)
    draw.line((3, 11, 11, 3), fill=(190, 210, 235))
    draw.line((4, 13, 13, 4), fill=(70, 86, 112))
    return image


def plunger():
    """A forged piston plunger: a rod ending in a wide head."""
    image, draw = canvas()
    draw.rectangle((7, 2, 8, 10), fill=(150, 154, 164))
    bevel(draw, (3, 10, 12, 13), (120, 124, 136))
    draw.line((7, 3, 7, 9), fill=(212, 216, 226))
    return image


def rivets():
    """Three tempered rivets, each a dome head on a short shank, heat-blued at the head."""
    image, draw = canvas()
    for x, y in ((3, 3), (9, 5), (5, 9)):
        draw.rectangle((x + 1, y + 3, x + 2, y + 5), fill=(120, 124, 134))
        draw.ellipse((x - 1, y - 1, x + 4, y + 3), fill=(70, 96, 170), outline=(34, 44, 90))
        draw.point((x, y), fill=(190, 210, 255))
    return image


def sawn_rod():
    image, draw = canvas()
    draw.line((2, 12, 12, 2), fill=(154, 164, 180), width=3)
    draw.line((3, 12, 12, 3), fill=(226, 232, 242))
    draw.polygon(((2, 11), (4, 10), (4, 13)), fill=(88, 98, 116))
    draw.polygon(((5, 8), (7, 7), (7, 10)), fill=(88, 98, 116))
    draw.polygon(((8, 5), (10, 4), (10, 7)), fill=(88, 98, 116))
    return image


def deployed_board():
    image, draw = canvas()
    bevel(draw, (2, 3, 13, 12), (42, 74, 82))
    draw.rectangle((4, 5, 11, 10), outline=(222, 174, 56))
    draw.line((5, 6, 10, 6), fill=(255, 220, 100), width=2)
    draw.line((5, 9, 10, 9), fill=(214, 162, 46))
    return image


def glue_bead():
    image, draw = canvas()
    draw.polygon(((8, 2), (13, 8), (12, 12), (8, 14), (4, 12), (3, 8)),
                 fill=(194, 126, 40), outline=(96, 58, 24))
    draw.line((6, 8, 8, 5), fill=(255, 218, 112), width=2)
    draw.point((9, 11), fill=(232, 172, 64))
    return image


def haunted_silica():
    image, draw = canvas()
    draw.polygon(((8, 1), (12, 6), (11, 13), (8, 15), (5, 12), (4, 6)),
                 fill=(112, 93, 164), outline=(58, 46, 104))
    draw.line((8, 2, 8, 14), fill=(210, 194, 255), width=2)
    draw.line((5, 7, 7, 9), fill=(164, 148, 218))
    draw.point((10, 5), fill=(236, 222, 255))
    return image

def bearing():
    """A steel ring with a ring of balls inside it, shining with plant oil."""
    image, draw = canvas()
    draw.ellipse((2, 2, 13, 13), fill=(150, 156, 168), outline=(70, 76, 90))
    draw.ellipse((5, 5, 10, 10), fill=(34, 36, 44), outline=(96, 100, 112))
    for x, y in ((8, 3), (12, 8), (8, 12), (3, 8)):
        draw.rectangle((x - 1, y - 1, x, y), fill=(206, 210, 220))
    draw.arc((3, 3, 12, 12), 200, 260, fill=(232, 214, 120))
    return image


def etched_rod():
    """An aluminium rod with a red rune scratched along it."""
    image, draw = canvas()
    draw.line((2, 13, 13, 2), fill=(176, 184, 196), width=3)
    draw.line((2, 12, 12, 2), fill=(222, 228, 238))
    for x, y in ((5, 9), (7, 7), (9, 5)):
        draw.line((x, y, x + 1, y + 1), fill=(176, 30, 40))
    draw.point((6, 6), fill=(176, 30, 40))
    return image


def gasket():
    """A flat black rubber ring with the burr of a cutting fluid at its edge."""
    image, draw = canvas()
    draw.ellipse((1, 1, 14, 14), fill=(36, 36, 40), outline=(18, 18, 22))
    draw.ellipse((5, 5, 10, 10), fill=(0, 0, 0, 0), outline=(18, 18, 22))
    draw.arc((2, 2, 13, 13), 200, 250, fill=(96, 96, 108))
    return image

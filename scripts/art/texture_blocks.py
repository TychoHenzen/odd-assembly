"""Deterministic 16x16 texture drawing helpers."""
from texture_primitives import SIZE, bevel, canvas, shade

def bricks(color, mortar, seed):
    image, draw = canvas(color, 8, seed)
    for row in range(4):
        draw.line((0, row * 4 + 3, 15, row * 4 + 3), fill=mortar)
        x = 7 if row % 2 else 15
        for line in (x, x - 8):
            if line >= 0:
                draw.line((line, row * 4, line, row * 4 + 3), fill=mortar)
    return image


def winding(color):
    side, draw = canvas(color, 3, 3)
    for y in range(1, 15, 2):
        draw.line((0, y, 15, y), fill=shade(color, 26))
        draw.line((0, y + 1, 15, y + 1), fill=shade(color, -34))
    for y in (0, 15):
        draw.line((0, y, 15, y), fill=(70, 72, 78))
    top, draw = canvas((104, 108, 116), 4, 4)
    for ring, tone in ((1, -34), (2, 26), (3, -34), (4, 26), (5, -34)):
        draw.rectangle((ring, ring, 15 - ring, 15 - ring), outline=shade(color, tone))
    draw.rectangle((6, 6, 9, 9), fill=(60, 62, 68))
    return side, top


def clad():
    image, draw = canvas((150, 156, 168), 5, 5)
    draw.rectangle((0, 0, 15, 15), outline=(104, 108, 118))
    # The wavy seam that a blast weld leaves between its two metals.
    for x in range(1, 15):
        y = 7 + (1 if x % 4 in (1, 2) else 0)
        draw.point((x, y), fill=(70, 74, 84))
        draw.line((x, y + 1, x, 14), fill=shade((112, 150, 190), -6 if (x + y) % 3 else 8))
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        draw.point((x, y), fill=(226, 230, 236))
    return image


def harness():
    image, draw = canvas((54, 56, 64), 4, 6)
    draw.rectangle((0, 0, 15, 15), outline=(32, 34, 40))
    for start, color in ((2, (196, 60, 48)), (5, (214, 128, 58)), (8, (70, 150, 210)), (11, (90, 180, 90))):
        points = [(0, start + 1), (4, start + 1), (7, 14 - start), (11, 14 - start), (15, start + 1)]
        draw.line(points, fill=color, width=1)
    bevel(draw, (6, 6, 9, 9), (190, 172, 90))
    return image


def insulator():
    """Grey stone with ribs, which the model's discs and pin cut from."""
    color = (150, 152, 158)
    image, draw = canvas(color, 4, 21)
    for y in range(0, SIZE, 4):
        draw.line((0, y, 15, y), fill=shade(color, 34))
        draw.line((0, y + 1, 15, y + 1), fill=shade(color, 12))
        draw.line((0, y + 3, 15, y + 3), fill=shade(color, -46))
    return image

"""Deterministic 16x16 texture drawing helpers."""
from texture_primitives import bevel, canvas, shade

def core(accent, symbol):
    """A machine core: a dark steel shell around a lit symbol, one point per filled mark."""
    image, draw = canvas((96, 102, 112), 4, 7)
    bevel(draw, (0, 0, 15, 15), (104, 110, 122))
    draw.rectangle((2, 2, 13, 13), fill=(40, 43, 50), outline=(66, 70, 80))
    for y, row in enumerate(symbol):
        for x, mark in enumerate(row):
            if mark != ".":
                draw.point((x + 4, y + 4), fill=shade(accent, {"x": 0, "o": 40, "-": -50}[mark]))
    for x, y in ((1, 1), (14, 1), (1, 14), (14, 14)):
        draw.point((x, y), fill=accent)
    return image


SYMBOLS = {
    "forge": ((232, 140, 52), (".xxxxxx.", "oxxxxxxo", ".xxxxxx.", "...xx...", "...xx...", "...xx...", "...xx...", "...--...")),
    "thermal": ((236, 78, 44), ("...x....", "..xx..x.", ".xxx.xx.", ".xoxxxx.", "xxooxoxx", "xooooox.", ".xoooxx.", "..xxxx..")),
    "reaction": ((74, 206, 150), ("..xxxx..", "...--...", "...--...", "..x..x..", ".xooo.x.", ".xoooox.", "xoooooox", ".xxxxxx.")),
    "logic": ((90, 160, 250), ("x.x..x.x", ".xxxxxx.", "xx-oo-xx", ".xoxxox.", ".xoxxox.", "xx-oo-xx", ".xxxxxx.", "x.x..x.x")),
    # The field core of HV: a manasteel blue ring around a lit middle.
    "field": ((86, 170, 255), (
        "..xxxx..", ".x....x.", "x..oo..x", "x.oxxo.x", "x.oxxo.x", "x..oo..x", ".x....x.", "..xxxx..")),
}


def crystal_bed(grown):
    image, draw = canvas((176, 170, 160), 10, 8)
    draw.rectangle((0, 0, 15, 15), outline=(120, 114, 106))
    draw.rectangle((2, 2, 13, 13), outline=(140, 134, 126))
    if grown:
        for x, y, tall in ((4, 11, 6), (7, 12, 9), (10, 11, 5), (12, 12, 7), (3, 6, 3)):
            draw.line((x, y - tall, x, y), fill=(98, 110, 150))
            draw.line((x + 1, y - tall + 1, x + 1, y), fill=(156, 170, 214))
            draw.point((x, y - tall), fill=(230, 236, 255))
    else:
        for x, y in ((5, 5), (10, 4), (7, 9), (11, 11), (4, 12)):
            draw.point((x, y), fill=(92, 96, 118))
    return image

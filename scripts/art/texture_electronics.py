"""Deterministic 16x16 texture drawing helpers."""
from texture_primitives import bevel, canvas, shade

def wafer(color, etched):
    image, draw = canvas()
    draw.ellipse((1, 1, 14, 14), fill=color, outline=shade(color, -50))
    draw.arc((2, 2, 13, 13), 180, 270, fill=shade(color, 60))
    if etched:
        for line in range(4, 13, 3):
            draw.line((line, 3 if 4 < line < 12 else 5, line, 12 if 4 < line < 12 else 10), fill=shade(color, 55))
            draw.line((3 if 4 < line < 12 else 5, line, 12 if 4 < line < 12 else 10, line), fill=shade(color, -45))
    return image


def seed():
    image, draw = canvas()
    draw.polygon(((8, 1), (12, 6), (9, 14), (5, 11), (4, 5)), fill=(120, 128, 170), outline=(64, 70, 104))
    draw.line((8, 2, 8, 12), fill=(196, 204, 240))
    draw.line((6, 5, 7, 11), fill=(156, 164, 208))
    return image


def junction():
    image, draw = canvas()
    draw.line((1, 8, 14, 8), fill=(196, 130, 70))
    bevel(draw, (4, 5, 11, 11), (70, 200, 214))
    draw.rectangle((4, 5, 6, 11), fill=(52, 60, 82))
    draw.point((9, 7), fill=(230, 255, 255))
    return image


def valve():
    image, draw = canvas()
    draw.ellipse((2, 2, 13, 13), fill=(134, 22, 26), outline=(70, 8, 12))
    draw.ellipse((5, 5, 10, 10), fill=(36, 6, 10))
    for line in ((8, 8, 8, 3), (8, 8, 4, 11), (8, 8, 12, 11)):
        draw.line(line, fill=(212, 84, 84))
    draw.arc((3, 3, 12, 12), 190, 260, fill=(232, 120, 118))
    return image


def catalyst():
    """The field catalyst: a lit blue diamond inside a dark one, with a violet point at each tip."""
    image, draw = canvas()
    draw.polygon(((8, 1), (14, 8), (8, 14), (2, 8)), fill=(36, 44, 76), outline=(88, 160, 230))
    draw.polygon(((8, 4), (11, 8), (8, 11), (5, 8)), fill=(96, 190, 255), outline=(190, 235, 255))
    draw.point((8, 8), fill=(255, 255, 255))
    for x, y in ((8, 0), (15, 8), (8, 15), (0, 8)):
        draw.point((x, y), fill=(150, 90, 200))
    return image


def ev_motor_core():
    """A titanium armature wound around a dark central hub."""
    image, draw = canvas()
    draw.ellipse((2, 2, 13, 13), fill=(58, 64, 78), outline=(24, 28, 38))
    draw.ellipse((5, 5, 10, 10), fill=(192, 154, 52), outline=(82, 64, 28))
    for angle in range(0, 360, 90):
        draw.arc((1, 1, 14, 14), angle, angle + 52, fill=(190, 198, 210), width=2)
    draw.point((7, 7), fill=(245, 220, 112))
    draw.point((8, 8), fill=(245, 220, 112))
    return image


def anchor():
    image, draw = canvas()
    draw.rectangle((2, 2, 13, 13), outline=(96, 220, 200))
    draw.rectangle((5, 5, 10, 10), fill=(40, 28, 64), outline=(176, 110, 240))
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        draw.line((x, y, 5 if x < 8 else 10, 5 if y < 8 else 10), fill=(130, 170, 230))
    draw.rectangle((7, 7, 8, 8), fill=(240, 230, 255))
    return image


def iv_storage_substrate():
    """A dark IV circuit plate with three luminous Ender storage contacts."""
    image, draw = canvas()
    bevel(draw, (2, 2, 13, 13), (66, 45, 93), 34)
    for x in (4, 7, 10):
        draw.line((x, 0, x, 2), fill=(206, 166, 87))
        draw.line((x, 13, x, 15), fill=(206, 166, 87))
    for x, y in ((7, 5), (4, 9), (10, 9)):
        draw.rectangle((x, y, x + 2, y + 2), fill=(28, 38, 63), outline=(81, 162, 168))
        draw.point((x + 1, y + 1), fill=(164, 251, 221))
    draw.line((8, 8, 8, 10), fill=(170, 113, 211))
    draw.point((8, 12), fill=(228, 182, 255))
    return image

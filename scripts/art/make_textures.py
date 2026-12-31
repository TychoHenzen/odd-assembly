"""Draws the 16x16 textures of the pack's own blocks and items.

    python scripts/art/make_textures.py

It needs Pillow and writes to kubejs/assets/odd/textures. The drawing uses a fixed seed, so
two runs give the same files.
"""
import os
import random

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "kubejs", "assets", "odd", "textures")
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


def save_images(folder, images):
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    for name, image in images.items():
        image.save(os.path.join(OUT, folder, name + ".png"))


def main():
    block = {
        "unfired_coke_bricks": bricks((142, 108, 84), (104, 78, 62), 11),
        "unfired_firebricks": bricks((186, 176, 160), (150, 140, 126), 12),
        "clad_steel": clad(), "wiring_harness": harness(),
        "crystal_bed": crystal_bed(False), "crystal_cluster": crystal_bed(True),
        "stone_insulator": insulator(),
    }
    for metal, color in (("cupronickel", (184, 132, 96)), ("kanthal", (170, 168, 130))):
        block[f"{metal}_winding"], block[f"{metal}_winding_top"] = winding(color)
    for name, (accent, symbol) in SYMBOLS.items():
        block[f"{name}_core"] = core(accent, symbol)
    item = {
        "silicon_seed": seed(), "resist_wafer": wafer((150, 74, 60), False),
        "developed_wafer": wafer((88, 96, 134), True),
        "doped_junction": junction(), "heart_valve": valve(), "pocket_anchor": anchor(),
        "glass_wool": wool(), "plant_fibre": fibre(), "salt_crust": crust(), "carbon_sheet": sheet(),
        "heated_lv_casing_plate": casing_plate((154, 160, 172), False),
        "quenched_lv_casing_plate": casing_plate((154, 160, 172), True),
        "heated_mv_casing_plate": casing_plate((202, 212, 228), False),
        "quenched_mv_casing_plate": casing_plate((202, 212, 228), True),
        "sawn_aluminium_rod": sawn_rod(), "deployed_board": deployed_board(),
        "glue_bead": glue_bead(), "haunted_silica": haunted_silica(),
        "tempered_rivets": rivets(), "field_catalyst": catalyst(), "ev_motor_core": ev_motor_core(),
        "carbon_slug": slug(), "smoked_sawdust": sawdust(), "tempered_rod": tempered_rod(), "forged_plunger": plunger(),
        "oiled_bearing": bearing(), "etched_rod": etched_rod(), "cut_gasket": gasket(),
        "electrolyzed_silicon": seed(), "separated_magnetite": canvas((76, 80, 90), 10, 47)[0],
    }
    save_images("block", block)
    save_images("item", item)


if __name__ == "__main__":
    main()

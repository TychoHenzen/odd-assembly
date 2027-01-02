"""Draws the 16x16 textures of the pack's own blocks and items.

    python scripts/art/make_textures.py

It needs Pillow and writes to kubejs/assets/odd/textures. The drawing uses a fixed seed, so
two runs give the same files.
"""
import os
from texture_primitives import canvas
from texture_blocks import bricks, clad, harness, insulator, winding
from texture_fields import SYMBOLS, core, crystal_bed
from texture_electronics import anchor, catalyst, ev_motor_core, iv_storage_substrate, junction, seed, valve, wafer
from texture_materials import casing_plate, crust, fibre, sawdust, sheet, slug, wool
from texture_mechanisms import bearing, deployed_board, etched_rod, gasket, glue_bead, haunted_silica, plunger
from texture_mechanisms import rivets, sawn_rod, tempered_rod

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "kubejs", "assets", "odd", "textures")


def save_images(folder, images):
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    for name, image in images.items():
        image.save(os.path.join(OUT, folder, name + ".png"))


def block_textures():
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
    return block


def item_textures():
    return {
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
        "iv_storage_substrate": iv_storage_substrate(),
        "carbon_slug": slug(), "smoked_sawdust": sawdust(), "tempered_rod": tempered_rod(), "forged_plunger": plunger(),
        "oiled_bearing": bearing(), "etched_rod": etched_rod(), "cut_gasket": gasket(),
        "electrolyzed_silicon": seed(), "separated_magnetite": canvas((76, 80, 90), 10, 47)[0],
    }


def main():
    save_images("block", block_textures())
    save_images("item", item_textures())


if __name__ == "__main__":
    main()

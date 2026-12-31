"""Which items that a quest asks for the shop has to sell.

The shop sells every raw material and crafting part that the quest book teaches. This module
says what counts as one, by item ID, and which of them the shop keeps out and why. The generator
refuses a quest whose raw material or part no shop sells and no reason here keeps out.

Tools, storage and other handy blocks are not goods. They stay a hand-picked list in shop.py
that does not grow, and the generator does not ask for them.
"""
import re

TIER = r"(?:ulv|lv|mv|hv|ev|iv|luv|zpm|uv)"

# What counts as a raw material or a part. An item matches when one pattern matches all of its ID.
GOODS = [re.compile(pattern) for pattern in (
    r"gtceu:raw_\w+",
    r"gtceu:crushed_\w+",
    r"exnihilosequentia:\w+_pieces",
    r"exnihilosequentia:crushed_\w+",
    r"allthecompressed:\w+",
    r"odd:compressed_\w+",
    r"minecraft:redstone",
    r"odd:\w*coin",
    r"gtceu:\w+_(?:ingot|plate|rod|gem|dust)",
    r"gtceu:sticky_resin",
    r"gtceu:\w+_cable",
    r"gtceu:\w+_(?:electronic|integrated)_circuit",
    rf"gtceu:{TIER}_(?:electric_motor|electric_piston|electric_pump|robot_arm|conveyor_module|emitter|sensor"
    r"|field_generator|fluid_regulator)",
    r"ae2:\w+_processor",
    r"ae2:fluix_crystal",
    r"gtceu:(?:vacuum_tube|diode|\w+_chip|resin_circuit_board)",
)]

# What the shop does not sell although it counts as a good, each with its reason. The same
# reasons are in docs/ROADMAP.md, section 3, rule 2, and section 11.
KEPT_OUT = [(re.compile(pattern), reason) for pattern, reason in (
    (r"odd:\w*coin", "buying coins with coins would make money from nothing"),
    (r"allthecompressed:dirt_2x", "a compost barrel makes the dirt, so buying the block would skip the barrel"),
    (r"gtceu:hot_\w+_ingot",
     "it is only a step in a blast furnace and cools into the plain ingot, which the shop sells"),
    (r"gtceu:(?:vacuum_tube|diode|\w+_chip|resin_circuit_board)",
     "an unusual craft makes it, from wafers, junctions or latex, so buying it would skip that craft"),
    (r"gtceu:(?:hv|ev|iv|luv|zpm|uv)_field_generator",
     "it takes a field core, so buying one would skip the field that makes the cores"),
    (r"gtceu:hv_emitter",
     "it takes seasonal runes and a reinforced slate, so buying one would skip those crafts"),
    (r"gtceu:gold_single_cable",
     "it comes from the polyethylene pool, so buying it would skip that in-world craft"),
    (r"gtceu:platinum_group_sludge_dust",
     "it is feedstock for the EV chemical process, so selling it would bypass the void miner"),
    (r"gtceu:ev_electric_motor",
     "it is a bulk gate part for the EV void miner, so the shop must not replace its production"),
    (r"gtceu:ev_(?:emitter|sensor)",
     "it takes Terrasteel and an epoxy printed board, so buying it would skip EV progression crafts"),
)]


def is_good(name):
    return any(pattern.fullmatch(name) for pattern in GOODS)


def reason_to_keep_out(name):
    """Returns why the shop does not sell the item, or None."""
    return next((reason for pattern, reason in KEPT_OUT if pattern.fullmatch(name)), None)

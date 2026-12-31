"""Writes every miniaturization field, for the game and for the turtles.

    python scripts/gen_fields.py

FIELDS below is the only place that says what stands where. The script turns it into the
recipe files in kubejs/data/odd/recipes/compact_crafting/ and into the module odd_fields.lua,
which the turtle program "field" reads. So a turtle never builds an old layout.

A field has square layers, the bottom layer first. Each letter is a block from
the field's "blocks", and "-" stays empty. test_checks.py fails when a file is out of date.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECIPES = os.path.join("kubejs", "data", "odd", "recipes", "compact_crafting")
MODULE = os.path.join("kubejs", "data", "computercraft", "lua", "rom", "modules", "turtle", "odd_fields.lua")

# A winding on every edge of the cube, with firebricks through the middle.
COIL = (("BWB", "WFW", "BWB"), ("W-W", "-F-", "W-W"), ("BWB", "WFW", "BWB"))
# Four hulls around a wiring harness. The lid, floor, corners and posts tell the cores apart.
CORE = (("CLC", "LLL", "CLC"), ("PHP", "HXH", "PHP"), ("CLC", "LLL", "CLC"))
SHELL = (("WWW", "WWW", "WWW"), ("WWW", "WXW", "WWW"), ("WWW", "WWW", "WWW"))
# The HV core: manasteel blocks round a hull at the top and the bottom, and HV hulls, HV casings and a
# wiring harness in the middle layer.
FIELD_CORE = (("MMM", "MHM", "MMM"), ("HEH", "EXE", "HEH"), ("MMM", "MHM", "MMM"))
EV_MOTOR_CORE = (
    ("TTT-T", "T---T", "T---T", "T---T", "TTTTT"),
    ("T---T", "-HHH-", "H---H", "-HHH-", "T---T"),
    ("T---T", "H---H", "H-X-H", "H---H", "T---T"),
    ("T---T", "-HHH-", "H---H", "-HHH-", "T---T"),
    ("TTTTT", "T---T", "T---T", "T---T", "TTTTT"),
)
HULL, HARNESS = "gtceu:mv_machine_hull", "odd:wiring_harness"


def coil(metal, frame, catalyst):
    # 12 windings hold the 48 wires and 48 foils that GregTech's assembler puts into six coils.
    return {"layers": COIL, "ticks": 200, "catalyst": catalyst, "output": (f"gtceu:{metal}_coil_block", 6),
            "blocks": {"W": f"odd:{metal}_winding", "B": f"gtceu:{frame}_frame", "F": "gtceu:firebricks"}}


def core(name, lid, corner, post, catalyst):
    return {"layers": CORE, "ticks": 400, "catalyst": catalyst, "output": (f"odd:{name}_core", 4),
            "blocks": {"H": HULL, "X": HARNESS, "L": lid, "C": corner, "P": post}}


def field_core():
    """Four field cores from a casing of manasteel blocks around six HV hulls, four HV casings and a harness."""
    return {"layers": FIELD_CORE, "ticks": 400, "catalyst": "odd:field_catalyst", "output": ("odd:field_core", 4),
            "blocks": {"M": "botania:manasteel_block", "H": "gtceu:hv_machine_hull", "E": "gtceu:hv_machine_casing",
                       "X": HARNESS}}


def ev_motor_core():
    """Two armatures from EV hulls and a titanium frame around a wiring harness."""
    return {"layers": EV_MOTOR_CORE, "ticks": 800, "catalyst": "odd:field_catalyst",
            "output": ("odd:ev_motor_core", 2),
            "blocks": {"T": "gtceu:titanium_frame", "H": "gtceu:ev_machine_hull", "X": HARNESS}}


def room(size, heart):
    return {"layers": SHELL, "ticks": 600, "catalyst": "odd:pocket_anchor",
            "output": (f"compactmachines:machine_{size}", 1), "blocks": {"W": "compactmachines:wall", "X": heart}}


FIELDS = {
    "miniaturized_frame": {
        "layers": SHELL, "ticks": 200, "catalyst": "minecraft:ender_pearl", "output": ("odd:miniaturized_frame", 4),
        "blocks": {"W": "gtceu:steel_frame", "X": "minecraft:redstone_block"}},
    "cupronickel_coil": coil("cupronickel", "bronze", "gtceu:tin_alloy_ingot"),
    "kanthal_coil": coil("kanthal", "aluminium", "minecraft:copper_ingot"),
    "forge_core": core("forge", "odd:packed_core_lid", "odd:canned_core_corner", "gtceu:steel_gearbox",
                       "gtceu:lv_electric_piston"),
    "thermal_core": core("thermal", "odd:packed_core_lid", "odd:canned_core_corner",
                         "gtceu:cupronickel_coil_block", "minecraft:blaze_powder"),
    "reaction_core": core("reaction", "odd:packed_core_lid", "odd:canned_core_corner", "gtceu:solid_machine_casing",
                          "bloodmagic:blankslate"),
    "logic_core": core("logic", "odd:packed_core_lid", "odd:canned_core_corner", "computercraft:computer_normal",
                       "ae2:charged_certus_quartz_crystal"),
    "field_core": field_core(),
    "ev_motor_core": ev_motor_core(),
    "machine_tiny": room("tiny", "minecraft:copper_block"),
    "machine_small": room("small", "minecraft:iron_block"),
    "machine_normal": room("normal", "minecraft:gold_block"),
    "machine_large": room("large", "gtceu:aluminium_block"),
    "machine_giant": room("giant", "minecraft:diamond_block"),
    "machine_maximum": room("maximum", "minecraft:netherite_block"),
}


def recipe(field):
    item, count = field["output"]
    data = {
        "type": "compactcrafting:miniaturization",
        "recipeSize": len(field["layers"][0]),
        "craftingTime": field["ticks"],
        # CompactCrafting 4.0.6 treats the outer pattern index as X, inner as Z.
        # The shared authored/turtle representation has rows Z, columns X.
        "layers": [{"type": "compactcrafting:mixed", "pattern": [list(column) for column in zip(*layer)]}
                   for layer in field["layers"]],
        "components": {mark: {"type": "compactcrafting:block", "block": block}
                       for mark, block in field["blocks"].items()},
        "catalyst": {"id": field["catalyst"]},
        "outputs": [{"id": item, "Count": count}],
    }
    return json.dumps(data, indent=2) + "\n"


def module():
    lines = ["-- The miniaturization fields. scripts/gen_fields.py writes this file, so change it there.",
             "-- Each layer has its rows from z- to z+ and each row its blocks from x- to x+.", "return {"]
    for name, field in FIELDS.items():
        lines += [f"  {name} = {{", f'    catalyst = "{field["catalyst"]}",', f'    product = "{field["output"][0]}",',
                  "    blocks = {"]
        lines += [f'      {mark} = "{block}",' for mark, block in field["blocks"].items()]
        lines += ["    },", "    layers = {"]
        lines += ["      { " + ", ".join(f'"{row}"' for row in layer) + " }," for layer in field["layers"]]
        lines += ["    },", "  },"]
    return "\n".join(lines + ["}"]) + "\n"


def files():
    """Returns {path from the repository root: text}."""
    found = {os.path.join(RECIPES, name + ".json"): recipe(field) for name, field in FIELDS.items()}
    return {**found, MODULE: module()}


def main():
    for path, text in files().items():
        with open(os.path.join(ROOT, path), "w", encoding="ascii", newline="\n") as file:
            file.write(text)
    print(f"Wrote {len(FIELDS)} fields")


if __name__ == "__main__":
    main()

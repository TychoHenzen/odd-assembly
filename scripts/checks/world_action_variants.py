"""Generated world actions for trees and concrete colors."""

TREE_SAPLINGS = {
    "oak": "oak_sapling", "spruce": "spruce_sapling", "birch": "birch_sapling", "jungle": "jungle_sapling",
    "acacia": "acacia_sapling", "dark_oak": "dark_oak_sapling", "cherry": "cherry_sapling",
    "mangrove": "mangrove_propagule",
}
COLORS = ("white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan",
          "purple", "blue", "brown", "green", "red", "black")


def tree_actions():
    """Actions that grow, shear or strip renewable trees."""
    for wood, sapling in TREE_SAPLINGS.items():
        yield (f"growing a {wood} tree", [f"minecraft:{sapling}", "!minecraft:dirt"],
               [f"4 minecraft:{wood}_log", f"2 minecraft:{sapling}", "minecraft:stick"])
        yield (f"shearing {wood} leaves", [f"minecraft:{sapling}", "!minecraft:dirt", "!minecraft:shears"],
               [f"16 minecraft:{wood}_leaves"])
        yield (f"stripping {wood} logs", [f"minecraft:{wood}_log", "!#minecraft:axes"],
               [f"minecraft:stripped_{wood}_log"])


def color_actions():
    """Actions that turn concrete powder into concrete."""
    for color in COLORS:
        yield (f"wetting {color} concrete powder",
               [f"minecraft:{color}_concrete_powder", "!1000 fluid:minecraft:water"],
               [f"minecraft:{color}_concrete"])

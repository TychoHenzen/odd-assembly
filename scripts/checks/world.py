"""What a player starts with, and what they can do in the world without a recipe.

check_pack.py begins at START and repeats over ACTIONS and all recipes. Both lists
are written by hand, so correct them here when the pack changes the island, the
mobs or the dimensions a player can reach. When in doubt they leave a source out,
because a false alarm is cheaper than a dead end that nobody sees.

An action is (what happens, inputs, outputs). An input is an ID, with a count in
front when it needs more than one. "#" marks a tag, "fluid:" a fluid in millibuckets,
and "!" something that is used but not used up.
"""

import re

from checks.world_actions import (
    ACTIONS as ACTIONS,
    fluid_container_actions as fluid_container_actions,
    ore_rules as ore_rules,
)

ENDLESS = float("inf")

# The default skyblock island, from config/skyblockbuilder/templates/default.nbt on
# the test server. Its chest is the only source with a limit. Its blocks count as
# endless because saplings and the sieve renew every one of them. Dirt is the exception: only
# a compost barrel makes more of it. The template holds 55 dirt and 26 grass blocks, and a grass
# block drops dirt when a player digs it up, so the island's dirt is a finite stack of 81 blocks.
# A craft that takes two allthecompressed:dirt_2x (162 dirt) is out of reach without compost.
START = {
    "minecraft:dirt": 81,
    "minecraft:grass_block": ENDLESS,
    "minecraft:oak_log": ENDLESS,
    "minecraft:oak_sapling": ENDLESS,
    "minecraft:chest": 1,
    "minecraft:ice": 1,
    "minecraft:lava_bucket": 1,
    "minecraft:sand": 32,
    "minecraft:melon_slice": 1,
    "minecraft:pumpkin_seeds": 1,
    "minecraft:sugar_cane": 1,
    "minecraft:cactus": 1,
    "minecraft:bamboo": 1,
    "minecraft:obsidian": 10,
}

# Ores do not generate in a void world, so do not suggest one as a missing ingredient.
NEVER_FOUND = re.compile(r"gtceu:.*_ore")


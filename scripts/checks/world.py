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

ANY_BARREL = "!#check_pack:barrels"
SHEARS = "!minecraft:shears"
PICKAXE = "!#minecraft:pickaxes"
GROWTH = "minecraft:bone_meal"

TREES = {
    "oak": "oak_sapling", "spruce": "spruce_sapling", "birch": "birch_sapling", "jungle": "jungle_sapling",
    "acacia": "acacia_sapling", "dark_oak": "dark_oak_sapling", "cherry": "cherry_sapling",
    "mangrove": "mangrove_propagule",
}
COLORS = ("white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan",
          "purple", "blue", "brown", "green", "red", "black")

ACTIONS = [
    # Mobs that spawn at night on a dark platform in the Overworld.
    ("zombie drops", [], ["minecraft:rotten_flesh", "minecraft:iron_ingot", "minecraft:carrot", "minecraft:potato"]),
    ("skeleton drops", [], ["minecraft:bone", "minecraft:arrow"]),
    # Ex Nihilo 5.0.0-build.9 WitchWaterBlock turns a normal skeleton into a
    # Wither Skeleton. Vanilla player kills have a 2.5% skull drop chance.
    ("witch water converts skeletons", ["!1000 fluid:exnihilosequentia:witch_water"],
     ["minecraft:wither_skeleton_skull"]),
    # Summon the native boss on the island; defeating it drops one star.
    ("summoning and defeating a Wither", ["3 minecraft:wither_skeleton_skull", "4 minecraft:soul_sand"],
     ["minecraft:nether_star"]),
    ("spider drops", [], ["minecraft:string", "minecraft:spider_eye"]),
    ("creeper drops", [], ["minecraft:gunpowder"]),
    ("enderman drops", [], ["minecraft:ender_pearl"]),
    ("witch drops", [], ["minecraft:redstone", "minecraft:glowstone_dust", "minecraft:sugar",
                         "minecraft:glass_bottle", "minecraft:stick"]),
    # ASSUMPTION: animals spawn on the island's grass in daylight, because the island's
    # biome is a normal Overworld one. Nobody has waited for a cow in the game yet.
    ("cow drops", ["!minecraft:grass_block"], ["minecraft:beef", "minecraft:leather"]),
    ("pig drops", ["!minecraft:grass_block"], ["minecraft:porkchop"]),
    ("sheep drops", ["!minecraft:grass_block"], ["minecraft:mutton", "minecraft:white_wool"]),
    ("chicken drops", ["!minecraft:grass_block"], ["minecraft:chicken", "minecraft:feather", "minecraft:egg"]),
    ("milking a cow", ["!minecraft:grass_block", "minecraft:bucket"], ["minecraft:milk_bucket"]),

    # Ex Nihilo dolls, added to a barrel of the fluid in the doll's tooltip.
    ("blaze doll", [ANY_BARREL, "exnihilosequentia:blaze_doll", "1000 fluid:minecraft:lava"], ["minecraft:blaze_rod"]),
    ("enderman doll", [ANY_BARREL, "exnihilosequentia:enderman_doll", "1000 fluid:exnihilosequentia:witch_water"],
     ["minecraft:ender_pearl"]),
    ("guardian doll", [ANY_BARREL, "exnihilosequentia:guardian_doll", "1000 fluid:exnihilosequentia:sea_water"],
     ["minecraft:prismarine_shard", "minecraft:prismarine_crystals", "minecraft:cod"]),
    ("shulker doll", [ANY_BARREL, "exnihilosequentia:shulker_doll", "1000 fluid:exnihilosequentia:witch_water"],
     ["minecraft:shulker_shell"]),
    ("bee doll", [ANY_BARREL, "exnihilosequentia:bee_doll", "1000 fluid:exnihilosequentia:witch_water"], ["@bees"]),
    ("shearing a hive", ["!@bees", "!minecraft:beehive", "!#minecraft:small_flowers", SHEARS],
     ["minecraft:honeycomb"]),
    ("bottling honey", ["!@bees", "!minecraft:beehive", "!#minecraft:small_flowers", "minecraft:glass_bottle"],
     ["minecraft:honey_bottle"]),

    # Water and lava.
    ("rain fills a barrel", [ANY_BARREL], ["1000 fluid:minecraft:water"]),
    ("melting ice", ["minecraft:ice"], ["1000 fluid:minecraft:water"]),
    ("lava over flowing water", ["!1000 fluid:minecraft:lava", "!1000 fluid:minecraft:water", PICKAXE],
     ["minecraft:cobblestone"]),
    ("lava poured on water", ["1000 fluid:minecraft:lava", "!1000 fluid:minecraft:water",
                              "!minecraft:diamond_pickaxe"], ["minecraft:obsidian"]),

    # Farming.
    ("farming wheat", ["minecraft:wheat_seeds"], ["minecraft:wheat", "2 minecraft:wheat_seeds"]),
    ("farming beetroot", ["minecraft:beetroot_seeds"], ["minecraft:beetroot", "2 minecraft:beetroot_seeds"]),
    ("farming carrots", ["minecraft:carrot"], ["2 minecraft:carrot"]),
    ("farming potatoes", ["minecraft:potato"], ["2 minecraft:potato", "minecraft:poisonous_potato"]),
    ("farming melons", ["!minecraft:melon_seeds"], ["minecraft:melon_slice"]),
    ("farming pumpkins", ["!minecraft:pumpkin_seeds"], ["minecraft:pumpkin"]),
    ("carving a pumpkin", ["minecraft:pumpkin", SHEARS], ["minecraft:carved_pumpkin", "4 minecraft:pumpkin_seeds"]),
    ("growing sugar cane", ["minecraft:sugar_cane", "!1000 fluid:minecraft:water"], ["2 minecraft:sugar_cane"]),
    ("growing cactus", ["minecraft:cactus", "!#minecraft:sand"], ["2 minecraft:cactus"]),
    ("growing bamboo", ["minecraft:bamboo"], ["2 minecraft:bamboo"]),
    ("growing cocoa", ["minecraft:cocoa_beans", "!minecraft:jungle_log"], ["2 minecraft:cocoa_beans"]),
    ("growing nether wart", ["minecraft:nether_wart", "!minecraft:soul_sand"], ["2 minecraft:nether_wart"]),
    ("growing sweet berries", ["minecraft:sweet_berries"], ["2 minecraft:sweet_berries"]),
    ("growing kelp", ["minecraft:kelp", "!1000 fluid:minecraft:water"], ["2 minecraft:kelp"]),
    ("growing chorus", ["minecraft:chorus_flower", "!minecraft:end_stone"],
     ["minecraft:chorus_fruit", "2 minecraft:chorus_flower"]),
    # ASSUMPTION: the island's biome grows the two flowers that most biomes have.
    ("bone meal on grass", ["!minecraft:grass_block", GROWTH],
     ["minecraft:poppy", "minecraft:dandelion", "minecraft:wheat_seeds"]),
    ("shearing grass", ["!minecraft:grass_block", GROWTH, SHEARS], ["minecraft:grass"]),

    # Ground that spreads or changes.
    ("sowing grass", ["exnihilosequentia:grass_seeds", "minecraft:dirt"], ["minecraft:grass_block"]),
    ("sowing mycelium", ["exnihilosequentia:mycelium_spores", "minecraft:dirt"], ["minecraft:mycelium"]),
    ("sowing crimson nylium", ["exnihilosequentia:crimson_nylium_spores", "minecraft:netherrack"],
     ["minecraft:crimson_nylium"]),
    ("sowing warped nylium", ["exnihilosequentia:warped_nylium_spores", "minecraft:netherrack"],
     ["minecraft:warped_nylium"]),
    ("bone meal on crimson nylium", ["!minecraft:crimson_nylium", GROWTH],
     ["minecraft:crimson_fungus", "minecraft:crimson_roots"]),
    ("bone meal on warped nylium", ["!minecraft:warped_nylium", GROWTH],
     ["minecraft:warped_fungus", "minecraft:warped_roots", "minecraft:nether_sprouts"]),
    ("growing a crimson fungus", ["minecraft:crimson_fungus", "!minecraft:crimson_nylium", GROWTH],
     ["minecraft:crimson_stem", "minecraft:nether_wart_block", "minecraft:shroomlight"]),
    ("growing a warped fungus", ["minecraft:warped_fungus", "!minecraft:warped_nylium", GROWTH],
     ["minecraft:warped_stem", "minecraft:warped_wart_block", "minecraft:shroomlight"]),
    ("silkworms on leaves", ["exnihilosequentia:silkworm", "#minecraft:leaves"],
     ["exnihilosequentia:infested_leaves"]),
    ("bottling water", ["minecraft:glass_bottle", "250 fluid:minecraft:water"], ["minecraft:potion"]),
    ("wetting dirt", ["minecraft:dirt", "!minecraft:glass_bottle", "!1000 fluid:minecraft:water"], ["minecraft:mud"]),

    # Blocks that break into something else.
    ("mining stone", ["minecraft:stone", PICKAXE], ["minecraft:cobblestone"]),
    ("mining deepslate", ["minecraft:deepslate", PICKAXE], ["minecraft:cobbled_deepslate"]),
    ("digging gravel", ["minecraft:gravel"], ["minecraft:flint"]),
    ("digging clay", ["minecraft:clay"], ["4 minecraft:clay_ball"]),
    ("breaking glowstone", ["minecraft:glowstone"], ["2 minecraft:glowstone_dust"]),
    ("mining a grown crystal bed", ["odd:crystal_cluster", PICKAXE], ["2 odd:silicon_seed", "odd:crystal_bed"]),
    ("breaking a melon", ["minecraft:melon"], ["3 minecraft:melon_slice"]),

    # Fishing.
    ("fishing", ["!minecraft:fishing_rod", "!1000 fluid:minecraft:water"],
     ["minecraft:cod", "minecraft:salmon", "minecraft:pufferfish", "minecraft:tropical_fish", "minecraft:ink_sac",
      "minecraft:lily_pad", "minecraft:name_tag", "minecraft:saddle", "minecraft:nautilus_shell"]),

    # Crafting recipes that have their logic in code, so their JSON says nothing.
    ("crafting a firework rocket", ["minecraft:paper", "minecraft:gunpowder"], ["3 minecraft:firework_rocket"]),
    ("crafting a firework star", ["minecraft:gunpowder", "#forge:dyes"], ["minecraft:firework_star"]),
    ("crafting a decorated pot", ["4 minecraft:brick"], ["minecraft:decorated_pot"]),
    ("crafting a floppy disk", ["minecraft:paper", "#forge:dusts/redstone"], ["computercraft:disk"]),
]

for wood, sapling in TREES.items():
    ACTIONS += [
        (f"growing a {wood} tree", [f"minecraft:{sapling}", "!minecraft:dirt"],
         [f"4 minecraft:{wood}_log", f"2 minecraft:{sapling}", "minecraft:stick"]),
        (f"shearing {wood} leaves", [f"minecraft:{sapling}", "!minecraft:dirt", SHEARS],
         [f"16 minecraft:{wood}_leaves"]),
        (f"stripping {wood} logs", [f"minecraft:{wood}_log", "!#minecraft:axes"], [f"minecraft:stripped_{wood}_log"]),
    ]
ACTIONS += [
    # An iron plate and a block in a crafting grid, with no recipe in the data. The craft takes any
    # block, so one stands for all of them. ASSUMPTION: cobblestone, which every skyblock player has.
    ("making GregTech facade covers", ["#forge:plates/iron", "minecraft:cobblestone"], ["6 gtceu:facade_cover"]),
    ("oak leaves decay", ["minecraft:oak_sapling", "!minecraft:dirt"], ["minecraft:apple"]),
    ("mangrove roots", ["minecraft:mangrove_propagule", "!minecraft:dirt"], ["minecraft:mangrove_roots"]),
]
for stem in ("crimson", "warped"):
    ACTIONS.append((f"stripping {stem} stems", [f"minecraft:{stem}_stem", "!#minecraft:axes"],
                    [f"minecraft:stripped_{stem}_stem"]))
for color in COLORS:
    ACTIONS.append((f"wetting {color} concrete powder",
                    [f"minecraft:{color}_concrete_powder", "!1000 fluid:minecraft:water"],
                    [f"minecraft:{color}_concrete"]))


def ore_rules(read):
    """Mining a GregTech ore block that an orechid grew. Other ore blocks have no source."""
    for ore in read.items_like(r"gtceu:(?!crushed_|purified_|refined_).*_ore"):
        raw = ore.replace("gtceu:", "gtceu:raw_").removesuffix("_ore")
        if raw in read.exports.items:
            yield read.world_rule(f"mining {ore}", [ore, PICKAXE], [raw])


def fluid_container_actions(buckets):
    """Filling and emptying a bucket, for each fluid that has a bucket item."""
    for fluid, bucket in buckets.items():
        yield f"filling a bucket with {fluid}", ["minecraft:bucket", f"1000 fluid:{fluid}"], [bucket]
        yield f"emptying a bucket of {fluid}", [bucket], [f"1000 fluid:{fluid}", "minecraft:bucket"]

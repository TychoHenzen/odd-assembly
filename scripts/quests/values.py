"""The value of every raw material, for shop prices and quest rewards.

One iron ingot's worth of raw ore is worth 1. The rarer a drop is in the sieve, the more
it is worth. Everything else gets its cost from the recipes, in scripts/checks/costs.py,
so a change here or in a recipe reaches every price with one run of gen_quests.py.
"""

# Four pieces from the sieve make one raw ore.
PIECES = {
    "iron": 0.25, "copper": 0.25, "tin": 0.35, "zinc": 0.5, "lead": 0.5, "nickel": 0.5, "gold": 0.75,
    "silver": 0.75, "aluminum": 1, "uranium": 2, "platinum": 4,
}

RAW_ORES = {
    "iron": "minecraft:raw_iron", "copper": "minecraft:raw_copper", "gold": "minecraft:raw_gold",
    "zinc": "gtceu:raw_sphalerite", "aluminum": "gtceu:raw_aluminium", "uranium": "gtceu:raw_uraninite",
}

RAW = {
    # The island
    "minecraft:cobblestone": 0.05, "minecraft:grass_block": 0.2, "minecraft:gravel": 0.1,
    "minecraft:sand": 0.15, "exnihilosequentia:dust": 0.2, "minecraft:clay_ball": 0.2, "minecraft:clay": 0.8,
    "minecraft:obsidian": 1,
    "exnihilosequentia:crushed_andesite": 0.2, "exnihilosequentia:crushed_diorite": 0.2,
    "exnihilosequentia:crushed_granite": 0.2, "minecraft:ice": 1, "minecraft:snowball": 0.1,
    "exnihilosequentia:andesite_pebble": 0.05, "exnihilosequentia:diorite_pebble": 0.05,
    "exnihilosequentia:granite_pebble": 0.05, "exnihilosequentia:stone_pebble": 0.05,
    # Plants. Dirt has no value of its own: a compost barrel turns eight leaves into one dirt, so it costs 0.1.
    "minecraft:oak_leaves": 0.0125,
    "minecraft:oak_log": 0.4, "minecraft:spruce_log": 0.4, "minecraft:birch_log": 0.4, "minecraft:jungle_log": 0.4,
    "minecraft:acacia_log": 0.4, "minecraft:dark_oak_log": 0.4, "minecraft:cherry_log": 0.4,
    "minecraft:mangrove_log": 0.4, "minecraft:stick": 0.05, "minecraft:sugar_cane": 0.2, "minecraft:cactus": 0.3,
    "minecraft:wheat": 0.2, "minecraft:wheat_seeds": 0.05, "minecraft:kelp": 0.2, "minecraft:bamboo": 0.1,
    "minecraft:cocoa_beans": 0.3, "minecraft:bone_meal": 0.2, "minecraft:nether_wart": 0.5,
    "minecraft:brown_mushroom": 0.5, "minecraft:red_mushroom": 0.5, "minecraft:vine": 0.3,
    "minecraft:jungle_leaves": 0.1,
    # Sieve drops without pieces
    "minecraft:flint": 0.2, "minecraft:coal": 0.6, "minecraft:charcoal": 0.6, "minecraft:redstone": 0.6,
    "minecraft:glowstone_dust": 1.5, "minecraft:blaze_powder": 2, "minecraft:gunpowder": 1, "minecraft:diamond": 10,
    "minecraft:amethyst_shard": 1, "minecraft:netherite_scrap": 40, "gtceu:tiny_sulfur_dust": 0.15,
    "gtceu:raw_emerald": 10, "gtceu:raw_salt": 1.5, "gtceu:raw_saltpeter": 1.5, "gtceu:raw_nether_quartz": 1.5,
    "gtceu:raw_apatite": 3, "gtceu:raw_sulfur": 1.5, "gtceu:raw_lapis": 2, "gtceu:raw_stibnite": 2,
    "gtceu:raw_pyrolusite": 2, "gtceu:raw_bauxite": 3, "gtceu:raw_realgar": 3, "gtceu:raw_graphite": 3,
    "gtceu:raw_certus_quartz": 2, "gtceu:raw_sapphire": 3, "gtceu:raw_cobaltite": 3,
    "gtceu:raw_vanadium_magnetite": 3, "gtceu:raw_cassiterite": 1.4, "gtceu:raw_tetrahedrite": 1.2,
    "gtceu:raw_ruby": 2, "minecraft:pointed_dripstone": 0.3,
    # Ores that the orechid grows and no sieve gives
    "gtceu:raw_galena": 3, "gtceu:raw_garnierite": 3, "gtceu:raw_chromite": 4, "gtceu:raw_molybdenite": 4,
    "gtceu:raw_cinnabar": 3, "gtceu:raw_cooperite": 16,
    # Mobs
    "minecraft:string": 0.4, "minecraft:bone": 0.6, "minecraft:rotten_flesh": 0.2, "minecraft:ender_pearl": 4,
    "minecraft:slime_ball": 1, "minecraft:leather": 1, "minecraft:feather": 0.4, "minecraft:spider_eye": 0.5,
    "minecraft:blaze_rod": 6, "minecraft:ghast_tear": 8,
    # Fluids, for each millibucket
    "fluid:minecraft:water": 0, "fluid:minecraft:lava": 0.001, "fluid:gtceu:steam": 0, "fluid:gtceu:oil": 0.002,
    "fluid:gtceu:oil_heavy": 0.002, "fluid:gtceu:oil_light": 0.002, "fluid:gtceu:oil_medium": 0.002,
    "fluid:gtceu:natural_gas": 0.002, "fluid:gtceu:creosote": 0.001,
    "fluid:odd:latex": 0.001,
    # A bucket of radon costs one uranium dust (about 373), because the large chemical reactor
    # gives the 8 plutonium ingots back as dust. The solver counts them as used up.
    "fluid:gtceu:radon": 0.4,
    # The HV emitter's circuits and seasonal runes have no priced raw-material route yet.
    "gtceu:hv_emitter": 100,
}
# Stone that a marimorphosis makes from plain stone for mana, and that no recipe makes.
for biome in ("plains", "forest", "taiga", "swamp", "desert", "mesa", "mountain", "fungal"):
    RAW[f"botania:metamorphic_{biome}_stone"] = 0.3
for metal, value in PIECES.items():
    RAW[f"exnihilosequentia:{metal}_pieces"] = value
    RAW[RAW_ORES.get(metal, f"gtceu:raw_{metal}")] = 4 * value

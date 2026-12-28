"""The forms of crafting that already gate the MV factory, from before the forms of forms.py.

A form is listed when taking out all its recipes leaves a player short of a quest item. Which recipe
types do was swept on 2026-12-25, one at a time, over every type in the export of a test server boot.
Left out are the crafting grids and furnaces, which are not forms of their own (docs/ROADMAP.md,
section 7.11), the four stations of stations.py, and GregTech's machines, which belong to the issues of
their tiers. The two machines that PBI 30 names, the fluid solidifier and the Hellfire Forge, are in.
A form of crafting that a later change adds to the pack belongs here once it gates.
"""

GATES_TODAY = {
    "pools": {"lychee:item_inside"},
    "clamp kiln": {"lychee:random_block_ticking"},
    "explosions": {"lychee:item_exploding"},
    "lightning": {"lychee:lightning_channeling"},
    "dripstone": {"lychee:dripstone_dripping"},
    "mechanical crafting": {"create:mechanical_crafting"},
    "sequenced assembly": {"create:sequenced_assembly"},
    "miniaturization": {"compactcrafting:miniaturization"},
    "blood altar": {"bloodmagic:altar"},
    "mana pool": {"botania:mana_infusion"},
    "extended crafting": {"extendedcrafting:shaped_table", "extendedcrafting:shapeless_table"},
    "hellfire forge": {"bloodmagic:soulforge"},
    "fluid solidifier": {"gtceu:fluid_solidifier"},
    "botania apothecary": {"botania:petal_apothecary"},
    "botania runic altar": {"botania:runic_altar"},
    "botania pure daisy": {"botania:pure_daisy", "botania:state_copying_pure_daisy"},
    "botania alternation": {"botania:gog_alternation"},
    "botania orechid": {"botania:orechid"},
    "botania twig wand": {"botania:twig_wand"},
    "turtles": {"computercraft:turtle"},
    "create compacting": {"create:compacting"},
    "create crushing": {"create:crushing"},
    "create filling": {"create:filling"},
    "fan washing": {"create:splashing"},
    "create mixing": {"create:mixing"},
    "create item application": {"create:item_application"},
    "sandpaper polishing": {"create:sandpaper_polishing"},
    "rolling mill": {"createaddition:rolling"},
    "heat sources": {"exnihilosequentia:heat"},
    "precipitation": {"exnihilosequentia:precipitate"},
    "barrel mixing": {"exnihilosequentia:transition"},
    "sieve": {"exnihilosequentia:sifting"},
    "tree tap": {"treetap:tap_extract"},
}

MV_FACTORY_GATES = {
    "barrel mixing", "barrel solidifying", "blood altar", "botania alternation", "botania apothecary",
    "botania pure daisy", "botania runic altar", "botania twig wand", "clamp kiln", "composting",
    "create filling", "create item application", "crook", "crucible", "dripstone", "explosions",
    "extended crafting", "falling anvil", "fan washing", "hammer", "heat sources", "lightning",
    "mana pool", "mechanical crafting", "miniaturization", "pools", "precipitation", "sandpaper polishing",
    "sequenced assembly", "sieve", "tree tap",
}

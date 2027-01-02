"""Adapters for Blood Magic. The fact "@altar:N" means a blood altar of the tier that a
recipe calls upgradeLevel N, with a knife to fill it. "@will" is demon will to spend."""
from .adapter import entries
from .rules import BLOOD_ORBS, Slot, need

SIMPLE_DUNGEON_LP = 80_000
MAGICIAN_ORB_CAPACITY = 150_000
SIMPLE_DUNGEON_LP_FACT = f"@bloodmagic:lp:{SIMPLE_DUNGEON_LP}"

# The altar's blocks for each tier, from AltarTier in the mod's jar. Any block can be a
# pillar, so only the runes and the caps count.
ACTIONS = [
    ("a blood altar", ["!bloodmagic:altar", "!bloodmagic:sacrificialdagger"], ["@altar:0"]),
    ("a tier 2 altar", ["!@altar:0", "!8 bloodmagic:blankrune"], ["@altar:1"]),
    ("a tier 3 altar", ["!@altar:1", "!28 bloodmagic:blankrune", "!4 minecraft:glowstone"], ["@altar:2"]),
    ("a tier 4 altar", ["!@altar:2", "!56 bloodmagic:blankrune", "!4 bloodmagic:largebloodstonebrick"], ["@altar:3"]),
    ("a tier 5 altar", ["!@altar:3", "!108 bloodmagic:blankrune", "!4 minecraft:beacon"], ["@altar:4"]),
    ("weakening a mob with a soul snare", ["bloodmagic:soulsnare"], ["bloodmagic:basemonstersoul"]),
    ("spending a demon soul", ["bloodmagic:basemonstersoul"], ["@will"]),
    # Native Edge of the Hidden Realm: 36 ritual stones, weak crystal, 80,000 LP.
    # The magician orb holds 150,000 LP; this fact means its tier-3 altar can fill it to the ritual cost.
    # ASSUMPTION: explore enough rooms (keys and Tau are randomized loot).
    ("exploring the Blood Magic simple dungeon",
     ["!bloodmagic:masterritualstone", "!36 bloodmagic:ritualstone", "!bloodmagic:ritualdiviner",
      "!bloodmagic:activationcrystalweak", "!bloodmagic:magicianbloodorb", f"!{SIMPLE_DUNGEON_LP_FACT}",
      "!@altar:2"],
     ["bloodmagic:weak_tau", "bloodmagic:strong_tau"]),
    (f"filling a magician blood orb with {SIMPLE_DUNGEON_LP:,} LP",
     ["!bloodmagic:magicianbloodorb", "!bloodmagic:sacrificialdagger", "!@altar:2"],
     [SIMPLE_DUNGEON_LP_FACT]),
]

# How much will each gem holds, from BloodMagicItems in the mod's jar. The forge takes its
# will from one gem, so a recipe that asks for more needs a better gem.
GEMS = (("bloodmagic:soulgempetty", 64), ("bloodmagic:soulgemlesser", 256), ("bloodmagic:soulgemcommon", 1024),
        ("bloodmagic:soulgemgreater", 4096))
# ASSUMPTION: a soul from an ordinary mob holds at least 1 will, enough for the first
# gem. The mod rolls the amount for each kill.
WILL_OF_ONE_SOUL = 1


def altar(recipe, context):
    yield ([need(f"@altar:{recipe['upgradeLevel']}"), context.read.slot(recipe["input"])],
           [context.read.output(recipe["output"])])


def soulforge(recipe, context):
    wanted = recipe.get("minimumDrain", 0)
    holders = tuple(gem for gem, capacity in GEMS if capacity >= wanted)
    if wanted <= WILL_OF_ONE_SOUL:
        holders = ("bloodmagic:basemonstersoul",) + holders
    slots = [need("bloodmagic:soulforge"), need(*holders)]
    if wanted:
        slots.append(Slot(("@will",), 1, True))
    slots += [context.read.slot(recipe[f"input{number}"]) for number in range(4) if f"input{number}" in recipe]
    yield slots, [context.read.output(recipe["output"])]


def alchemy_table(recipe, context):
    slots = [need("bloodmagic:alchemytable"), need(*BLOOD_ORBS[max(recipe["upgradeLevel"], 1) - 1:])]
    yield slots + [context.read.slot(entry) for entry in recipe["input"]], [context.read.output(recipe["output"])]


def reaction_input(recipe):
    ingredient = recipe["input"]
    if isinstance(ingredient, dict):
        return {**ingredient, "count": recipe.get("inputsize", 1)}
    return ingredient


def reaction_chamber(recipe, context):
    read = context.read
    slots = [need("bloodmagic:alchemicalreactionchamber"), read.slot(recipe["tool"], consumed=False),
             read.slot(reaction_input(recipe))]
    slots += [read.slot(recipe[field]) for field in ("inputFluid",) if field in recipe]
    made = [read.output(recipe["output"])] + [read.output(entry["type"]) for entry in entries(recipe.get("addedoutput"))
                                              if entry["chance"] > 0 or entry["mainchance"] > 0]
    if "outputFluid" in recipe:
        made.append(read.output(recipe["outputFluid"]))
    yield slots, made


def array(recipe, context):
    # An array that has an effect instead of an item names bedrock as its output.
    if recipe["output"].get("item") != "minecraft:bedrock":
        yield ([need("bloodmagic:arcaneashes"), context.read.slot(recipe["baseinput"]),
                context.read.slot(recipe["addedinput"])], [context.read.output(recipe["output"])])


ADAPTERS = {
    "bloodmagic:altar": altar,
    "bloodmagic:soulforge": soulforge,
    "bloodmagic:alchemytable": alchemy_table,
    "bloodmagic:arc": reaction_chamber,
    "bloodmagic:array": array,
}

IGNORED = {
    # These only change the effects in a flask, a filter, an upgrade tome or an anointed tool.
    *("bloodmagic:flask_" + name for name in (
        "potionlength", "potionpotency", "potioneffect", "potiontransform", "potionfill", "potionflasktransform",
        "potioncycle")),
    "bloodmagic:filteralchemytable", "bloodmagic:filter_copy", "bloodmagic:tome_combine", "bloodmagic:arc_potion",
    "bloodmagic:anointment_apply", "bloodmagic:livingdowngrade",
    # The Mark of the Falling Tower drops ores from the sky. No player gets that far in
    # milestone 1, so the check leaves it out.
    "bloodmagic:meteor",
}

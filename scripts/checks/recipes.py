"""Adapters that turn recipes into rules, one per recipe type. GregTech's machine
recipes have their own module, gregtech.py.

An adapter is a function that takes the recipe JSON and the Context and yields
(slots, outputs). To support a new recipe type, add a line to ADAPTERS. Most types
fit `machine`, for example:

    "create:mixing": machine("create:mechanical_mixer", "ingredients", "results"),
"""
from collections import namedtuple

from .rules import need

# read is the Reader. stations maps a crafting station to every key that can stand in
# for it, such as a GregTech electric furnace for the vanilla furnace.
Context = namedtuple("Context", "read stations")


def machine(station, inputs, outputs):
    """An adapter for a recipe that turns the JSON field `inputs` into the field
    `outputs` at a block or item called `station`. Use None when it needs none. Both
    fields can hold one entry or a list, and several field names are given as a tuple."""
    def adapt(recipe, context):
        slots = [need(*context.stations.get(station, (station,)))] if station else []
        for field in _names(inputs):
            slots += [context.read.slot(entry) for entry in _entries(recipe.get(field))]
        made = [context.read.output(entry) for field in _names(outputs) for entry in _entries(recipe.get(field))]
        yield slots, made
    return adapt


def _names(fields):
    return (fields,) if isinstance(fields, str) else fields


def _entries(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def crafting(recipe, context):
    read = context.read
    if "pattern" in recipe:
        cells = [recipe["key"][mark] for row in recipe["pattern"] for mark in row if mark in recipe["key"]]
        fits_inventory = len(recipe["pattern"]) <= 2 and max(map(len, recipe["pattern"])) <= 2
    else:
        cells = recipe["ingredients"]
        fits_inventory = len(cells) <= 4
    slots = [read.slot(cell, consumed=not _is_tool(cell)) for cell in cells]
    if not fits_inventory:
        slots.append(need("minecraft:crafting_table"))
    yield slots, [read.output(recipe["result"])]


def _is_tool(cell):
    # A tool loses durability in the grid but stays.
    return isinstance(cell, dict) and str(cell.get("tag")).startswith("forge:tools/")


def stonecutting(recipe, context):
    yield ([need("minecraft:stonecutter"), context.read.slot(recipe["ingredient"])],
           [(recipe["result"], recipe.get("count", 1))])


SIEVE = r"exnihilosequentia:.*_sieve"
BARREL = r"exnihilosequentia:.*_barrel"
WOODEN_CRUCIBLE = r"exnihilosequentia:.*(?<!fired)_crucible"
HAMMER = r"exnihilosequentia:.*_hammer"
CROOK = r"exnihilosequentia:.*_crook"
# A better mesh also gives what the meshes below it give, because the pack keeps
# flattenSieveRecipes = true in config/exnihilosequentia-common.toml.
MESHES = ("string", "flint", "iron", "diamond", "emerald", "netherite")


def sifting(recipe, context):
    weakest = min(MESHES.index(roll["mesh"]) for roll in recipe["rolls"] if roll["chance"] > 0)
    slots = [need(*context.read.items_like(SIEVE)),
             need(*(f"exnihilosequentia:{mesh}_mesh" for mesh in MESHES[weakest:])),
             context.read.slot(recipe["input"])]
    if recipe.get("waterlogged"):
        slots.append(need("fluid:minecraft:water", amount=1000))
    yield slots, [context.read.output(recipe["result"])]


def with_tool(pattern):
    """Breaking a block with a hammer or a crook."""
    def adapt(recipe, context):
        yield ([need(*context.read.items_like(pattern)), context.read.slot(recipe["input"])],
               [context.read.output(result) for result in recipe["results"] if result.get("chance", 1) > 0])
    return adapt


def compost(recipe, context):
    # A barrel turns 1000 units into one dirt (maxSolidAmount in the Ex Nihilo config).
    slot = context.read.slot(recipe["input"])
    per_dirt = -(-1000 // recipe["amount"])
    yield [need(*context.read.items_like(BARREL)), slot._replace(amount=per_dirt)], [("minecraft:dirt", 1)]


def melting(recipe, context):
    if recipe["crucibleType"] == "wood":
        slots = [need(*context.read.items_like(WOODEN_CRUCIBLE))]
    else:
        slots = [need("exnihilosequentia:fired_crucible"), need("@heat")]
    yield slots + [context.read.slot(recipe["input"])], [context.read.output(recipe["fluidResult"])]


def heat(recipe, context):
    yield [need(context.read.block(recipe["block"]))], [("@heat", 1)]


def barrel(*inputs):
    """A reaction in a barrel. Ex Nihilo names a fluid that must be there "fluid"
    or "fluidInTank" and lets a catalyst block stand below the barrel."""
    def adapt(recipe, context):
        slots = [need(*context.read.items_like(BARREL))]
        slots += [context.read.slot(recipe[field], consumed=field != "catalyst") for field in inputs]
        yield slots, [context.read.output(recipe["result"])]
    return adapt


def miniaturization(recipe, context):
    # ASSUMPTION: one of each block is enough to count as reachable, because the
    # recipe gives patterns instead of block counts, and all blocks here renew.
    slots = [need("compactcrafting:field_projector", amount=4), context.read.slot(recipe["catalyst"])]
    for component in recipe["components"].values():
        if component["block"] != "minecraft:air":
            slots.append(context.read.slot(context.read.block(component["block"])))
    yield slots, [context.read.output(output) for output in recipe["outputs"]]


def compacting(recipe, context):
    drawer = need(*context.read.items_like(r"functionalstorage:.*compacting.*"))
    for source, target in (("higher_input", "lower_input"), ("lower_input", "higher_input")):
        yield [drawer, context.read.slot(recipe[source])], [context.read.output(recipe[target])]


ADAPTERS = {
    "minecraft:crafting_shaped": crafting,
    "minecraft:crafting_shapeless": crafting,
    "kubejs:shaped": crafting,
    "kubejs:shapeless": crafting,
    "gtceu:crafting_shaped_strict": crafting,
    "gtceu:crafting_shaped_energy_transfer": crafting,
    "gtceu:crafting_shaped_fluid_container": crafting,
    "computercraft:impostor_shaped": crafting,
    "computercraft:impostor_shapeless": crafting,
    "computercraft:shapeless": crafting,
    "computercraft:turtle": crafting,
    "computercraft:turtle_overlay": crafting,
    "computercraft:computer_upgrade": crafting,
    "minecraft:smelting": machine("minecraft:furnace", "ingredient", "result"),
    "minecraft:blasting": machine("minecraft:blast_furnace", "ingredient", "result"),
    "minecraft:smoking": machine("minecraft:smoker", "ingredient", "result"),
    "minecraft:campfire_cooking": machine("minecraft:campfire", "ingredient", "result"),
    "minecraft:stonecutting": stonecutting,
    "minecraft:smithing_transform": machine("minecraft:smithing_table", ("template", "base", "addition"), "result"),
    "exnihilosequentia:sifting": sifting,
    "exnihilosequentia:crushing": with_tool(HAMMER),
    "exnihilosequentia:harvest": with_tool(CROOK),
    "exnihilosequentia:compost": compost,
    "exnihilosequentia:melting": melting,
    "exnihilosequentia:heat": heat,
    "exnihilosequentia:precipitate": barrel("fluid", "input"),
    "exnihilosequentia:solidifying": barrel("fluidInTank", "fluidOnTop"),
    "exnihilosequentia:transition": barrel("fluidInTank", "catalyst"),
    "compactcrafting:miniaturization": miniaturization,
    "functionalstorage:custom_compacting": compacting,
}

# These types have their logic in code instead of JSON. Most only change the color,
# contents or trim of an item. world.py has rules for the ones that make a new item.
IGNORED = {
    "almostunified:client_recipe_tracker",  # Tells recipe viewers which recipes were converted.
    "minecraft:smithing_trim", "minecraft:crafting_decorated_pot",
    *("minecraft:crafting_special_" + name for name in (
        "armordye", "bannerduplicate", "bookcloning", "firework_rocket", "firework_star", "firework_star_fade",
        "mapcloning", "mapextending", "repairitem", "shielddecoration", "shulkerboxcoloring", "suspiciousstew",
        "tippedarrow")),
    *("computercraft:" + name for name in (
        "clear_colour", "colour", "disk", "printout", "pocket_computer_upgrade", "turtle_upgrade")),
    "functionalstorage:framed_recipe", "gtceu:crafting_facade_cover", "gtceu:crafting_tool_head_replace",
}

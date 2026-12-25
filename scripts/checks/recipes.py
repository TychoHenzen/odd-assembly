"""Adapters that turn recipes into rules, one per recipe type. GregTech's machine
recipes have their own module, gregtech.py.

An adapter is a function that takes the recipe JSON and the Context and yields
(slots, outputs). To support a new recipe type, add a line to ADAPTERS. Most types
fit `machine`, for example:

    "create:mixing": machine("create:mechanical_mixer", "ingredients", "results"),
"""
from collections import Counter

from . import ae2, blood_magic, botania, create, lychee, rechiseled
from .adapter import crafting, grid, machine
from .rules import Slot, need

# Mods with several recipe types have a module each. It holds their ADAPTERS, the types
# they IGNORE, and the ACTIONS that need no recipe.
MODULES = (create, botania, blood_magic, lychee, ae2, rechiseled)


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


def field_cells(recipe):
    """How many blocks of each component one miniaturization field takes."""
    # Only a mixed layer brings its own size, so a recipe of nothing else may leave it out.
    size, cells = recipe.get("recipeSize", 0), Counter()
    for layer in recipe["layers"]:
        kind = layer["type"].split(":")[-1]
        if kind == "filled":
            cells[layer["component"]] += size * size
        elif kind == "hollow":
            cells[layer["wall"]] += 4 * (size - 1)
        elif kind == "mixed":
            cells.update(mark for row in layer["pattern"] for mark in row)
        elif kind != "empty":
            raise ValueError(f"unknown layer type {kind}")
    return cells


def miniaturization(recipe, context):
    slots = [need("compactcrafting:field_projector", amount=4), context.read.slot(recipe["catalyst"])]
    cells = field_cells(recipe)
    for mark, component in recipe["components"].items():
        if cells[mark] and component["block"] != "minecraft:air":
            slots.append(Slot((context.read.block(component["block"]),), cells[mark], True))
    yield slots, [context.read.output(output) for output in recipe["outputs"]]


def compacting(recipe, context):
    drawer = need(*context.read.items_like(r"functionalstorage:.*compacting.*"))
    for source, target in (("higher_input", "lower_input"), ("lower_input", "higher_input")):
        yield [drawer, context.read.slot(recipe[source])], [context.read.output(recipe[target])]


def tapping(recipe, context):
    """A Tree Tap on a log. One bucket stays under the tap, and the log stays too."""
    read = context.read
    slots = [need("treetap:tap"), need("minecraft:bucket"), read.slot(recipe["log"], consumed=False)]
    if "harvest_item" in recipe:
        slots.append(read.slot(recipe["harvest_item"]))
    yield slots, [read.output(recipe["result"])]


# The table and the auto table for each grid size of Extended Crafting.
TABLES = {size: (f"extendedcrafting:{name}_table", f"extendedcrafting:{name}_auto_table")
          for size, name in ((3, "basic"), (5, "advanced"), (7, "elite"), (9, "ultimate"))}


def extended_table(recipe, context):
    if "pattern" in recipe:
        cells = grid(recipe)
        size = max(len(recipe["pattern"]), *map(len, recipe["pattern"]))
    else:
        cells = recipe["ingredients"]
        size = next(size for size in TABLES if size * size >= len(cells))
    # A recipe may name its tier, from 1 to 4. Only that table then makes it.
    tier = recipe.get("tier", 0)
    sizes = [list(TABLES)[tier - 1]] if tier else [table for table in TABLES if table >= size]
    slots = [need(*(table for size in sizes for table in TABLES[size]))]
    yield slots + [context.read.slot(cell) for cell in cells], [context.read.output(recipe["result"])]


def with_alternators(*stations):
    """An Extended Crafting recipe in a 3x3 grid that needs other blocks around it."""
    def adapt(recipe, context):
        cells = grid(recipe) if "pattern" in recipe else recipe["ingredients"]
        slots = [need(station) for station in stations]
        yield slots + [context.read.slot(cell) for cell in cells], [context.read.output(recipe["result"])]
    return adapt


def combination(recipe, context):
    """The crafting core fuses its input with the items on the pedestals around it.

    It runs on Forge Energy, which a GregTech cable gives to a block that touches it (the pack
    keeps GregTech's native EU to FE on and its converters off), so power still flows only from
    GregTech into the other mod. The recipe's rate of 512 FE per tick is what an MV cable of
    128 EU per tick gives at 4 FE per EU, which is why MV power is needed.
    """
    stations = [need("extendedcrafting:crafting_core"), need("extendedcrafting:pedestal"),
                need("@power:2")]
    cells = [recipe["input"], *recipe["ingredients"]]
    yield stations + [context.read.slot(cell) for cell in cells], [context.read.output(recipe["result"])]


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
    "treetap:tap_extract": tapping,
    "extendedcrafting:combination": combination,
    "extendedcrafting:shaped_table": extended_table,
    "extendedcrafting:shapeless_table": extended_table,
    "extendedcrafting:shaped_ender_crafter": with_alternators(
        "extendedcrafting:ender_crafter", "extendedcrafting:ender_alternator"),
    "extendedcrafting:shaped_flux_crafter": with_alternators(
        "extendedcrafting:flux_crafter", "extendedcrafting:flux_alternator", "@power:1"),
}

# These types have their logic in code instead of JSON. Most only change the color,
# contents or trim of an item. world.py has rules for the ones that make a new item.
IGNORED = {
    "patchouli:shapeless_book_recipe",  # A guide book, which nothing needs.
    "almostunified:client_recipe_tracker",  # Tells recipe viewers which recipes were converted.
    "minecraft:smithing_trim", "minecraft:crafting_decorated_pot",
    *("minecraft:crafting_special_" + name for name in (
        "armordye", "bannerduplicate", "bookcloning", "firework_rocket", "firework_star", "firework_star_fade",
        "mapcloning", "mapextending", "repairitem", "shielddecoration", "shulkerboxcoloring", "suspiciousstew",
        "tippedarrow")),
    *("computercraft:" + name for name in (
        "clear_colour", "colour", "disk", "printout", "pocket_computer_upgrade", "turtle_upgrade")),
    "functionalstorage:framed_recipe", "gtceu:crafting_tool_head_replace",
    # Has no JSON to read, so the action "making GregTech facade covers" in world.py stands for it.
    "gtceu:crafting_facade_cover",
    # They copy or color tickets, and carry a wallet's coins over into a better wallet.
    # ASSUMPTION: no quest or recipe asks for a ticket or for a wallet above leather.
    *("lightmanscurrency:" + name for name in ("crafting_wallet_upgrade", "ticket", "ticket_master", "coupon")),
    # Made of every singularity, and the pack has none before UV.
    "extendedcrafting:ultimate_singularity",
}
for module in MODULES:
    ADAPTERS.update(module.ADAPTERS)
    IGNORED |= module.IGNORED

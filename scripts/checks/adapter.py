"""The building blocks of recipe adapters. recipes.py explains what an adapter is."""
from collections import namedtuple

from .rules import need

# read is the Reader. stations maps a crafting station to every key that can stand in
# for it, such as a GregTech electric furnace for the vanilla furnace. adapters maps each
# recipe type to its adapter, for recipes that hold another recipe.
Context = namedtuple("Context", "read stations adapters")


def machine(station, inputs, outputs):
    """An adapter for a recipe that turns the JSON field `inputs` into the field
    `outputs` at a block or item called `station`. Use None when it needs none, and a
    tuple when it needs several things. Both fields can hold one entry or a list, and
    several field names are given as a tuple."""
    def adapt(recipe, context):
        slots = [need(*context.stations.get(key, (key,))) for key in names(station or ())]
        for field in names(inputs):
            slots += [context.read.slot(entry) for entry in entries(recipe.get(field))]
        made = [context.read.output(entry) for field in names(outputs) for entry in entries(recipe.get(field))]
        yield slots, made
    return adapt


def names(fields):
    return (fields,) if isinstance(fields, str) else fields


def entries(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def crafting(recipe, context):
    read = context.read
    if "pattern" in recipe:
        cells = grid(recipe)
        fits_inventory = len(recipe["pattern"]) <= 2 and max(map(len, recipe["pattern"])) <= 2
    else:
        cells = recipe["ingredients"]
        fits_inventory = len(cells) <= 4
    slots = [read.slot(cell, consumed=not _is_tool(cell)) for cell in cells]
    if not fits_inventory:
        slots.append(need("minecraft:crafting_table"))
    yield slots, [read.output(recipe["result"])]


def _is_tool(cell):
    # A tool loses durability in the grid but stays. A blood orb stays too.
    return isinstance(cell, dict) and (str(cell.get("tag")).startswith(("forge:tools/", "gtceu:tools/"))
                                       or cell.get("type") == "bloodmagic:bloodorb")


def wrapped(field):
    """An adapter for a recipe that holds the real recipe in one of its fields."""
    def adapt(recipe, context):
        yield from context.adapters[recipe[field]["type"]](recipe[field], context)
    return adapt


def grid(recipe):
    """The filled cells of a shaped recipe."""
    return [recipe["key"][mark] for row in recipe["pattern"] for mark in row if mark in recipe["key"]]

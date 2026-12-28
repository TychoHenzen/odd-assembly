"""The adapter for Botania's brewery."""
from .rules import Slot, brewed, need

# The brewery fills an empty container with a brew, and the filled one is another item.
CONTAINERS = {"botania:vial": "botania:brew_vial", "botania:flask": "botania:brew_flask"}


def brew(recipe, context):
    """A brew is the filled container with the key of the brew, written as in rules.brewed."""
    read = context.read
    for empty, full in CONTAINERS.items():
        yield ([need("botania:brewery"), need("@mana"), Slot((empty,), 1, True)]
               + [read.slot(entry) for entry in recipe["ingredients"]], [(brewed(full, recipe["brew"]), 1)])

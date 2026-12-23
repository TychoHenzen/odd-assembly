"""Adapters for Lychee's recipes in the world. A recipe has its inputs in "item_in" and
its results in "post", a list of actions that drop items, place blocks and more."""
from collections import defaultdict

from .adapter import crafting, entries
from .rules import Slot, UnknownIngredient, need

# What sets off each type of recipe, as a list of needs. Each need lists the blocks and
# items that can meet it.
TRIGGERS = {
    "item_burning": (),
    "item_inside": (),
    "block_interacting": (),
    "block_clicking": (),
    "random_block_ticking": (),
    "anvil_crafting": (("minecraft:anvil",),),
    "block_crushing": (),
    "lightning_channeling": (("minecraft:lightning_rod",),),
    "item_exploding": (("minecraft:tnt", "gtceu:powderbarrel"),),
    "block_exploding": (("minecraft:tnt", "gtceu:powderbarrel"),),
    "dripstone_dripping": (("minecraft:pointed_dripstone",),),
}
# Block fields, and what stands there when the recipe does not say.
BUCKET = 1000
# The block that the actions "place" and "break" replace, where it is not "block_in".
USED_UP = {"block_crushing": "landing_block", "dripstone_dripping": "target_block"}
BLOCKS = {"block_in": None, "falling_block": "minecraft:anvil", "landing_block": None, "source_block": None,
          "target_block": None}


def in_world(kind):
    def adapt(recipe, context):
        read = context.read
        slots = [need(*options) for options in TRIGGERS[kind]]
        taken = [read.slot(entry) for entry in entries(recipe.get("item_in"))]
        slots += taken
        if kind == "block_crushing":
            recipe = {"falling_block": BLOCKS["falling_block"], **recipe}
        crafts = _crafts_per_block(recipe)
        for field in BLOCKS:
            if recipe.get(field) not in (None, "*"):
                options = read.block_state(recipe[field])
                if not options:
                    raise UnknownIngredient(f"the field {field} matches no block, so nothing can set it off")
                amount = BUCKET if options[0].startswith("fluid:") else 1
                slots.append(Slot(options, amount, crafts > 0 and field == USED_UP.get(kind, "block_in")))
        # A block that lasts for several crafts makes a rule for all of them at once.
        slots = [slot._replace(amount=slot.amount * max(crafts, 1)) if slot.consumed and slot in taken else slot
                 for slot in slots]
        made = list(_made(entries(recipe.get("post")), read))
        if "item_out" in recipe:
            made.append(read.output(recipe["item_out"]))
        yield slots, [(key, amount * max(crafts, 1)) for key, amount in made]
    return adapt


def _crafts_per_block(recipe):
    """How many crafts use up the block that the recipe works on, or 0 when it stays."""
    for action in entries(recipe.get("post")):
        if action["type"].split(":")[-1] in ("place", "break"):
            return round(1 / _chance(action))
    return 0


def _chance(action):
    """The chance that an action runs, from its condition."""
    chance = 1
    for condition in entries(action.get("contextual")):
        if condition["type"].split(":")[-1] == "chance":
            chance *= condition["chance"]
    return chance


def missed(recipe, read):
    """How much of each output a craft fails to give on average. See costs.missed."""
    lost = defaultdict(float)
    crafts = max(_crafts_per_block(recipe), 1)
    _average(entries(recipe.get("post")), read, 1, lost)
    return {key: amount * crafts for key, amount in lost.items()}


def _average(actions, read, share, lost):
    for action in actions:
        kind, odds = action["type"].split(":")[-1], share * _chance(action)
        if kind == "random":
            choices, rolls = entries(action["entries"]), action.get("rolls", 1)
            if isinstance(rolls, dict):
                rolls = (rolls["min"] + rolls["max"]) / 2
            total = sum(choice.get("weight", 1) for choice in choices) + action.get("empty_weight", 0)
            for choice in choices:
                _average([choice], read, odds * rolls * choice.get("weight", 1) / total, lost)
        elif kind in ("drop_item", "place"):
            for key, amount in _made([action], read):
                lost[key] += amount * (1 - odds)


def _made(actions, read):
    for action in actions:
        kind = action["type"].split(":")[-1]
        if kind == "drop_item":
            yield read.output(action)
        elif kind == "place" and action.get("block") not in (None, "*", "minecraft:air"):
            yield read.block_state(action["block"])[0], 1
        elif kind == "random":
            yield from _made(entries(action["entries"]), read)
        elif kind == "if":
            yield from _made(entries(action.get("then")) + entries(action.get("else")), read)


ADAPTERS = {f"lychee:{kind}": in_world(kind) for kind in TRIGGERS}
ADAPTERS["lychee:crafting"] = crafting
IGNORED = set()

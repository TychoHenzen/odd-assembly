"""Adapters for Lychee's recipes in the world. A recipe has its inputs in "item_in" and
its results in "post", a list of actions that drop items, place blocks and more."""
from .adapter import crafting, entries
from .rules import need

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
BLOCKS = {"block_in": None, "falling_block": "minecraft:anvil", "landing_block": None, "source_block": None,
          "target_block": None}


def in_world(kind):
    def adapt(recipe, context):
        read = context.read
        slots = [need(*options) for options in TRIGGERS[kind]]
        slots += [read.slot(entry) for entry in entries(recipe.get("item_in"))]
        if kind == "block_crushing":
            recipe = {"falling_block": BLOCKS["falling_block"], **recipe}
        for field in BLOCKS:
            if recipe.get(field) not in (None, "*"):
                # Only the action "break" or "place" uses the block up, but a block that
                # renews makes no difference, so the check asks for it once.
                slots.append(need(*read.block_state(recipe[field])))
        made = list(_made(entries(recipe.get("post")), read))
        if "item_out" in recipe:
            made.append(read.output(recipe["item_out"]))
        yield slots, made
    return adapt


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

"""Adapters for Applied Energistics 2 and its addons."""
from .adapter import entries, machine
from .lychee import BUCKET
from .rules import Slot, need


# Same notation as world.ACTIONS.
ACTIONS = [
    # The condenser needs a storage component that has room for the whole craft. A 16k
    # component is too small for a singularity.
    ("a matter condenser", ["!ae2:condenser", "!ae2:cell_component_1k", "256 minecraft:cobblestone"],
     ["ae2:matter_ball"]),
    ("a matter condenser with a bigger component", [
        "!ae2:condenser", "!ae2:cell_component_64k", "256000 minecraft:cobblestone"], ["ae2:singularity"]),
    # Clicking a P2P tunnel with one of these items changes its kind.
    *(("attuning a P2P tunnel", ["ae2:me_p2p_tunnel", "!" + with_item], [f"ae2:{kind}_p2p_tunnel"])
      for kind, with_item in (("item", "minecraft:hopper"), ("fluid", "minecraft:bucket"),
                              ("redstone", "minecraft:redstone"), ("light", "minecraft:torch"),
                              ("fe", "ae2:energy_acceptor"))),
    # A block in the middle of the grid and a cable anchor on each of its four sides. The mod's
    # recipe takes any block, so one stands for all of them. ASSUMPTION: cobblestone is the
    # block, because every skyblock player has it.
    ("making AE2 facades", ["minecraft:cobblestone", "4 ae2:cable_anchor"], ["4 ae2:facade"]),
]


def transform(recipe, context):
    """Items that turn into the result, in water or in an explosion."""
    blast = recipe.get("circumstance", {}).get("type") == "explosion"
    cause = need("minecraft:tnt", "gtceu:powderbarrel") if blast else need("fluid:minecraft:water")
    yield ([cause] + [context.read.slot(entry) for entry in recipe["ingredients"]],
           [context.read.output(recipe["result"])])


def entropy_made(output, read):
    """What an entropy recipe leaves behind: a block, a fluid, drops, or all three."""
    if "block" in output:
        yield read.block(output["block"]["id"]), 1
    if "fluid" in output:
        yield "fluid:" + output["fluid"]["id"], BUCKET
    for drop in entries(output.get("drops")):
        yield read.output(drop)


def entropy(recipe, context):
    """The entropy manipulator heats or cools one block or one source of fluid in the world. It stays in
    the hand, and what it works on is used up."""
    source = recipe["input"].get("block") or recipe["input"]["fluid"]
    taken = context.read.block(source["id"])
    # A source of fluid is a bucket, and a block is one.
    amount = max(1, BUCKET * taken.startswith("fluid:"))
    slots = [need("ae2:entropy_manipulator"), Slot((taken,), amount, True)]
    yield slots, list(entropy_made(recipe["output"], context.read))


def reaction(recipe, context):
    """Advanced AE's reaction chamber. Each input is an ingredient with an amount."""
    read = context.read
    slots = [need("advanced_ae:reaction_chamber")]
    slots += [read.slot(entry["ingredient"])._replace(amount=entry.get("amount", 1))
              for entry in entries(recipe.get("input_items"))]
    slots.append(need("fluid:" + recipe["fluid"]["fluidStack"]["FluidName"]))
    # The recipe holds AE2's own form of a stack, where "#" is the count.
    output = recipe["output"]
    yield slots, [(("fluid:" if output["#c"] == "ae2:f" else "") + output["id"], output["#"])]


ADAPTERS = {
    "ae2:transform": transform,
    "ae2:charger": machine("ae2:charger", "ingredient", "result"),
    "ae2:entropy": entropy,
    "advanced_ae:reaction": reaction,
}
IGNORED = {
    "ae2:facade",  # Its action above reads it, because the recipe has no JSON.
    "ae2:matter_cannon",  # Says how hard each kind of ammunition hits.
    "ae2wtlib:combine", "ae2wtlib:upgrade",  # Put terminals together that are made already.
}

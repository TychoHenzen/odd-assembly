"""Checks that each form of crafting that the pack uses as a gate still is one.

A form of crafting is a station, a tool or a mechanic in the world that has recipes of its own,
and the type of those recipes names it. It gates the progression when two things hold:

- Without every recipe of its type, a player cannot reach some quest item.
- The machines of a tier take at least MIN_CRAFTS crafts of it. A craft that a factory needs
  only once or twice is a toll, which a player pays by hand and never automates.
"""
from collections import namedtuple

from . import world
from .factory import MACHINES, REST, demand
from .solver import Solver

MIN_CRAFTS = 10

# quest_item is a quest item that a player loses along with the form. makes lists what the form
# makes for the tier, because a form also has recipes that the tier does not need.
Gate = namedtuple("Gate", "name kind quest_item makes")
STONES = tuple(f"botania:metamorphic_{biome}_stone" for biome in (
    "plains", "forest", "taiga", "swamp", "desert", "mesa", "mountain", "fungal"))
GATES = (
    Gate("the alchemy table", "bloodmagic:alchemytable", "gtceu:mv_electric_motor", ("odd:oiled_bearing",)),
    Gate("the alchemy array", "bloodmagic:array", "gtceu:mv_assembler", ("odd:etched_rod",)),
    Gate("the Alchemical Reaction Chamber", "bloodmagic:arc", "gtceu:mv_electric_pump", ("odd:cut_gasket",)),
    Gate("the Botanical Brewery", "botania:brew", "gtceu:mv_assembler", ("botania:brew_vial[botania:speed]",)),
    Gate("the marimorphosis", "botania:marimorphosis", "gtceu:mv_machine_hull", STONES),
)
# Forms that gated something before the five above did. Each one still has to.
KEPT = (
    "bloodmagic:altar", "bloodmagic:soulforge", "botania:mana_infusion", "botania:petal_apothecary",
    "botania:pure_daisy", "botania:runic_altar", "botania:orechid", "compactcrafting:miniaturization",
    "create:mechanical_crafting", "create:sequenced_assembly", "create:item_application",
)


def kinds_of(recipes):
    """Maps the name of each recipe to its type."""
    return {recipe["id"]: recipe["type"] for recipe in recipes}


def lost_without(rules, kinds, kind, tasks):
    """The quest items that a player reaches now and cannot reach once no recipe of the type is left."""
    with_all = Solver(rules, world.START, unlikely=world.NEVER_FOUND.fullmatch)
    rest = [rule for rule in rules if kinds.get(rule.name) != kind]
    without = Solver(rest, world.START, unlikely=world.NEVER_FOUND.fullmatch)
    return [key for key in tasks if with_all.reaches(key) and not without.reaches(key)]


def crafts_of(gate, kinds, demanded, recipe):
    """How many crafts of the form the MV factory takes for what the gate makes. A recipe of the
    form counts its crafts, and a part that only a flower in the world gives counts the parts."""
    items, crafts = demanded
    total = 0
    for key in gate.makes:
        name = recipe.get(key)
        total += crafts[name] if kinds.get(name) == gate.kind else items.get(key, 0)
    return total


def form_report(rules, kinds, tasks, cheapest):
    """Yields (gate, quest items lost, crafts) for each gate."""
    demanded = demand({**MACHINES, **REST}, *cheapest)
    for gate in GATES:
        yield gate, lost_without(rules, kinds, gate.kind, tasks), crafts_of(gate, kinds, demanded, cheapest[1])


def gate_problems(gate, lost, crafts):
    if gate.quest_item not in lost:
        yield (f"without every recipe of {gate.name} ({gate.kind}), a player can still reach {gate.quest_item}, "
               "so it gates nothing")
    if crafts < MIN_CRAFTS:
        yield (f"{gate.name} is a toll: the MV factory takes {crafts:.0f} crafts of it, and a gate takes at "
               f"least {MIN_CRAFTS}")


def kept_problems(rules, kinds, tasks):
    for kind in KEPT:
        if not lost_without(rules, kinds, kind, tasks):
            yield f"{kind} gated a quest item before, and without its recipes a player now reaches all of them"


def form_problems(rules, kinds, tasks, cheapest):
    """One line of text for each form that is not a gate any more."""
    for gate, lost, crafts in form_report(rules, kinds, tasks, cheapest):
        yield from gate_problems(gate, lost, crafts)
    yield from kept_problems(rules, kinds, tasks)


def print_forms(rules, kinds, tasks, cheapest):
    for gate, lost, crafts in form_report(rules, kinds, tasks, cheapest):
        print(f"{gate.name} ({gate.kind}): {crafts:.0f} crafts in the MV factory, a player loses {len(lost)} quest items")
        print(f"    including {gate.quest_item}" if gate.quest_item in lost else f"    but not {gate.quest_item}")

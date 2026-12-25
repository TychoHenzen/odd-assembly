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
    Gate("the Botanical Brewery", "botania:brew", "gtceu:mv_electric_pump", ("botania:brew_vial[botania:speed]",)),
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


class Forms:
    """The forms of crafting, checked against the rules of one pack. kinds maps the name of a
    recipe to its type, and plan is (tasks, cheapest): the quest items, and what prices.cheapest returns."""

    def __init__(self, rules, kinds, plan):
        self.rules, self.kinds = rules, kinds
        self.tasks, cheapest = plan
        self.recipe = cheapest[1]
        self.items, self.crafts = demand({**MACHINES, **REST}, *cheapest)
        self.everything = self.solver(rules)

    @staticmethod
    def solver(rules):
        return Solver(rules, world.START, unlikely=world.NEVER_FOUND.fullmatch)

    def lost_without(self, kind):
        """The quest items that a player reaches now and cannot reach once no recipe of the type is left."""
        without = self.solver([rule for rule in self.rules if self.kinds.get(rule.name) != kind])
        lost = self._reached(self.everything) - self._reached(without)
        return [key for key in self.tasks if key in lost]

    def _reached(self, solver):
        return {key for key in self.tasks if solver.reaches(key)}

    def crafts_of(self, gate):
        """How many crafts of the form the MV factory takes for what the gate makes."""
        return sum(self._count(key, gate.kind) for key in gate.makes)

    def _count(self, key, kind):
        """A recipe of the form counts its crafts, and a part that only a flower gives counts the parts."""
        name = self.recipe.get(key)
        if self.kinds.get(name) == kind:
            return self.crafts[name]
        return self.items.get(key, 0)

    def report(self):
        """Yields (gate, quest items lost, crafts) for each gate."""
        for gate in GATES:
            yield gate, self.lost_without(gate.kind), self.crafts_of(gate)

    def problems(self):
        """One line of text for each form that is not a gate any more."""
        for gate, lost, crafts in self.report():
            yield from gate_problems(gate, lost, crafts)
        for kind in KEPT:
            if not self.lost_without(kind):
                yield f"{kind} gated a quest item before, and without its recipes a player now reaches all of them"

    def print(self):
        for gate, lost, crafts in self.report():
            note = ("but not", "including")[gate.quest_item in lost]
            print(f"{gate.name} ({gate.kind}): {crafts:.0f} crafts in the MV factory, "
                  f"a player loses {len(lost)} quest items")
            print(f"    {note} {gate.quest_item}")


def gate_problems(gate, lost, crafts):
    if gate.quest_item not in lost:
        yield (f"without every recipe of {gate.name} ({gate.kind}), a player can still reach {gate.quest_item}, "
               "so it gates nothing")
    if crafts < MIN_CRAFTS:
        yield (f"{gate.name} is a toll: the MV factory takes {crafts:.0f} crafts of it, and a gate takes at "
               f"least {MIN_CRAFTS}")

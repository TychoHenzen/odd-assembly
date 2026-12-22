"""Builds the full rule list from the exports, and prints answers from the solver."""
from collections import Counter

from . import world
from .gregtech import TIERS, GregTech
from .recipes import ADAPTERS, BARREL, IGNORED, Context
from .rules import Reader, Rule, UnknownIngredient, merge


class Reach:
    def __init__(self, exports):
        self.read = Reader(exports)
        exports.item_tags["check_pack:barrels"] = self.read.items_like(BARREL)
        gregtech = GregTech(exports, self.read)
        context = Context(self.read, gregtech.stations())
        self.rules = list(gregtech.setup)
        self.no_adapter = Counter()
        self.problems = []
        self._bad_world_ids(exports)
        for name, inputs, outputs in [*world.ACTIONS, *world.fluid_container_actions(exports.buckets)]:
            self.rules.append(self.read.world_rule(name, inputs, outputs))
        for recipe in exports.recipes:
            self._add_recipe(recipe, gregtech, context)

    def _add_recipe(self, recipe, gregtech, context):
        kind, name = recipe["type"], recipe["id"]
        try:
            if kind in gregtech.types:
                self.rules += gregtech.recipe_rules(name, recipe["json"])
            elif kind in ADAPTERS:
                self.rules += [Rule(name, merge(slots), made) for slots, made in ADAPTERS[kind](recipe["json"], context)]
            elif kind not in IGNORED:
                self.no_adapter[kind] += 1
        except (UnknownIngredient, KeyError, TypeError, IndexError) as error:
            self.problems.append(f"recipe {name} ({kind}): the adapter cannot read it: {error!r}")

    def _bad_world_ids(self, exports):
        """A typo in world.py would silently hide a source, so check its IDs too."""
        terms = [term for _, inputs, outputs in world.ACTIONS for term in inputs + outputs] + list(world.START)
        for term in terms:
            name = term.lstrip("!").split(" ")[-1]
            known = (name.startswith("@") or name in exports.items
                     or name.startswith("#") and name[1:] in exports.item_tags
                     or name.startswith("fluid:") and name[6:] in exports.fluids)
            if not known:
                self.problems.append(f"scripts/checks/world.py: unknown ID {name}")


def describe(key):
    """Names a key for people."""
    if not key.startswith("@"):
        return key
    kind, _, rest = key[1:].partition(":")
    if kind == "power":
        return f"{TIERS[int(rest)].upper()} power"
    if kind == "run":
        machine, tier, _ = rest.rsplit(":", 2)
        return f"a working {machine}" + (" on steam" if tier == "steam" else f" at {TIERS[int(tier)].upper()}")
    return {"built": f"the {rest} multiblock", "coil": f"{rest} K coils", "heat": "a heat source",
            "research": f"the research {rest}"}.get(kind, f"{kind} {rest}".strip())


def print_chain(solver, key):
    for number, (made, rule, used) in enumerate(solver.chain(key), 1):
        if rule is None:
            print(f"{number:4}. {describe(made)}: the starting island")
        elif not used:
            print(f"{number:4}. {describe(made)}: {rule.name}")
        else:
            print(f"{number:4}. {describe(made)}: {rule.name}, using {', '.join(dict.fromkeys(map(describe, used)))}")

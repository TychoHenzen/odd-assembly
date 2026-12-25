"""Builds the full rule list from the exports, and prints answers from the solver."""
from collections import Counter

from . import world
from .adapter import Context
from .gregtech import TIERS, GregTech
from .recipes import ADAPTERS, BARREL, IGNORED, MODULES
from .rules import Reader, Rule, UnknownIngredient, merge
from .solver import Solver


# What players do without a recipe, from world.py and the module of each mod.
ACTIONS = world.ACTIONS + [action for module in MODULES for action in getattr(module, "ACTIONS", ())]


class Reach:
    def __init__(self, exports):
        self.read = Reader(exports)
        exports.item_tags["check_pack:barrels"] = self.read.items_like(BARREL)
        gregtech = GregTech(exports, self.read)
        context = Context(self.read, gregtech.stations(), ADAPTERS)
        self.rules = list(gregtech.setup)
        self.no_adapter = Counter()
        # The recipe type of each recipe ID, for the checks that take away a whole form of crafting
        # (forms.py and stations.py).
        self.kinds = {recipe["id"]: recipe["type"] for recipe in exports.recipes}
        self.problems = []
        self._bad_world_ids(exports)
        for name, inputs, outputs in [*ACTIONS, *world.fluid_container_actions(exports.buckets)]:
            self.rules.append(self.read.world_rule(name, inputs, outputs))
        self.rules += world.ore_rules(self.read)
        for recipe in exports.recipes:
            self._add_recipe(recipe, gregtech, context)

    def solver(self, rules=None):
        """A solver for the rules (all of them by default) in the world that a player starts in."""
        return Solver(self.rules if rules is None else rules, world.START, unlikely=world.NEVER_FOUND.fullmatch)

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
        """A typo in an action would silently hide a source, so check these IDs too."""
        terms = [term for _, inputs, outputs in ACTIONS for term in inputs + outputs] + list(world.START)
        for term in terms:
            name = term.lstrip("!").split(" ")[-1]
            known = (name.startswith("@") or name in exports.items
                     or name.startswith("#") and name[1:] in exports.item_tags
                     or name.startswith("fluid:") and name[6:] in exports.fluids)
            if not known:
                self.problems.append(f"scripts/checks: an action names the unknown ID {name}")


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
            "research": f"the research {rest}", "altar": f"a blood altar for level {rest} recipes",
            "will": "demon will"}.get(kind, f"{kind} {rest}".strip())


def print_chain(solver, key):
    for number, (made, rule, used) in enumerate(solver.chain(key), 1):
        if rule is None:
            print(f"{number:4}. {describe(made)}: the starting island")
        elif not used:
            print(f"{number:4}. {describe(made)}: {rule.name}")
        else:
            print(f"{number:4}. {describe(made)}: {rule.name}, using {', '.join(dict.fromkeys(map(describe, used)))}")

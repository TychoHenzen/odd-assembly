"""The four vanilla stations that cook or upgrade one item are gates (docs/ROADMAP.md, section 7.10).

check_pack.py runs this after a server boot, because it reads the recipes that the boot exports.
For each station it takes away every recipe of its type and asks what a player loses, and it counts
how many crafts of the station the MV factory takes. A station that costs the player no quest item,
or that the factory uses fewer than ten times, is a toll and not a gate.
"""
from . import world
from .solver import Solver

# The recipe type of each station's crafts.
FORMS = {
    "blast furnace": "minecraft:blasting",
    "smoker": "minecraft:smoking",
    "campfire": "minecraft:campfire_cooking",
    "smithing table": "minecraft:smithing_transform",
}
# docs/ROADMAP.md, rule 2: a craft that a factory needs once or twice is a toll (CLAUDE.md).
MIN_CRAFTS = 10


def pack_without(rules):
    """Returns without(drop), which solves the pack with the recipes named in drop taken away."""
    def without(drop):
        return Solver([entry for entry in rules if entry.name not in drop], world.START,
                      unlikely=world.NEVER_FOUND.fullmatch)
    return without


def lost_quest_items(without, drop, quest_keys):
    """The quest items that a player reaches, and no longer reaches without the recipes in drop."""
    before, after = without(()), without(drop)
    return [key for key in quest_keys if before.reaches(key) and not after.reaches(key)]


def station_recipes(kinds, form):
    """The recipe IDs of one station's type."""
    return {name for name, found in kinds.items() if found == FORMS[form]}


def station_gates(without, kinds, quest_keys):
    """Maps each station to the quest items that a player loses without its recipes."""
    return {form: lost_quest_items(without, station_recipes(kinds, form), quest_keys) for form in FORMS}


def gate_lines(gates):
    """One line per station that names a few of the quest items it gates, for the check's output."""
    return [f"{form}: a player loses {len(lost)} quest items without its recipes, such as {', '.join(lost[:3])}"
            for form, lost in gates.items() if lost]


def crafts_on(form, kinds, crafts):
    """How many crafts of the pack's own recipes on one station the MV factory takes."""
    recipes = station_recipes(kinds, form)
    return sum(count for name, count in crafts.items() if name in recipes and name.startswith("odd:"))


def station_problems(gates, kinds, crafts):
    """Lists every station that is no gate. crafts maps a recipe ID to the crafts that the factory takes."""
    problems = []
    for form, lost in gates.items():
        if not lost:
            problems.append(f"without the recipes of the {form}, a player still reaches every quest item")
        taken = crafts_on(form, kinds, crafts)
        if taken < MIN_CRAFTS:
            problems.append(f"the MV factory takes {taken:.0f} crafts of the pack's own recipes on the {form}, "
                            f"fewer than {MIN_CRAFTS}")
    return problems

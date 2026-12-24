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


def pack_solver(rules, drop):
    return Solver([entry for entry in rules if entry.name not in drop], world.START,
                  unlikely=world.NEVER_FOUND.fullmatch)


def lost_quest_items(rules, drop, quest_keys, solve=pack_solver):
    """The quest items that a player reaches, and no longer reaches without the recipes in drop."""
    before, after = solve(rules, ()), solve(rules, drop)
    return [key for key in quest_keys if before.reaches(key) and not after.reaches(key)]


def station_problems(rules, kinds, quest_keys, crafts, solve=pack_solver):
    """Lists every station that is no gate. crafts maps a recipe ID to the crafts that the factory takes."""
    problems = []
    for form, kind in FORMS.items():
        recipes = {name for name, found in kinds.items() if found == kind}
        if not lost_quest_items(rules, recipes, quest_keys, solve):
            problems.append(f"without the recipes of the {form}, a player still reaches every quest item")
        taken = sum(count for name, count in crafts.items() if name in recipes and name.startswith("odd:"))
        if taken < MIN_CRAFTS:
            problems.append(f"the MV factory takes {taken:.0f} crafts of the pack's own recipes on the {form}, "
                            f"fewer than {MIN_CRAFTS}")
    return problems

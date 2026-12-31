"""Checks the pack against the data that the last test server boot exported.

    python scripts/check_pack.py                     check IDs and quest items
    python scripts/check_pack.py --why ITEM          print a chain of recipes to an item
    python scripts/check_pack.py --without ITEM ...  list what a player loses without these
    python scripts/check_pack.py --gates             list what uses each part of the pack, and ways around it
    python scripts/check_pack.py --factory           count the odd crafts behind an MV factory
    python scripts/check_pack.py --form FORM         list the quest items that a player loses without a form of crafting

The check fails when a script or quest names an ID that does not exist, or when a
player cannot reach an item that a quest asks for, or when a quest does not come after the quests whose
items it cannot be done without (scripts/checks/needs.py). It also fails when a player can
reach the first Tesla coil without lightning or an HV polarizer (scripts/checks/coil.py), when a recipe
for an HV or higher field generator takes no field core (scripts/checks/field_core.py), when a form
stops gating a quest or MV factory item, or when a GregTech machine gate falls under 10 crafts in the
MV factory (scripts/checks/forms.py).
scripts/checks/allowlist.txt
holds the accepted exceptions, scripts/checks/world.py the starting resources, and
scripts/checks/recipes.py the adapter for each recipe type. Write a fluid as
fluid:minecraft:water. Exit code 0 means no problems.
"""
import argparse
import os
import sys

sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "quests"))
import prices  # noqa: E402
from checks import world  # noqa: E402
from checks.casing_line import print_crafts as print_casing_line_crafts  # noqa: E402
from checks.casing_line import problems as casing_line_problems  # noqa: E402
from checks.exports import load_exports  # noqa: E402
from checks.factory import MACHINES, REST, factory_demand, print_factory  # noqa: E402
from checks.forms import (  # noqa: E402
    FORMS,
    GATES_TODAY,
    GREGTECH_MACHINES,
    MACHINE_FORMS,
    form_problems,
    lost_quest_items,
    machine_gate_problems,
)
from checks.forms_report import print_form_crafts  # noqa: E402
from checks.gates import print_gates  # noqa: E402
from checks.reach import Reach, describe, print_chain  # noqa: E402
from checks.references import quest_tasks, read_quests  # noqa: E402
from checks.solver import Solver  # noqa: E402
from checks.stations import pack_without, station_gates, station_problems  # noqa: E402
from checks.pack import check as run_pack_check  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWLIST = os.path.join(ROOT, "scripts", "checks", "allowlist.txt")


def read_allowlist():
    allowed = {}
    with open(ALLOWLIST, encoding="utf-8") as file:
        for number, line in enumerate(file, 1):
            entry, _, reason = line.partition("#")
            if entry.strip():
                if not reason.strip():
                    sys.exit(f"FAIL: allowlist.txt line {number} gives no reason")
                allowed[entry.strip()] = number
    return allowed


def solve(reach, banned=()):
    return Solver(reach.rules, world.START, banned, unlikely=world.NEVER_FOUND.fullmatch)


def find_key(name, exports):
    if name in exports.items or name.startswith("fluid:") and name[6:] in exports.fluids:
        return name
    if name in exports.fluids:
        return "fluid:" + name
    sys.exit(f"FAIL: there is no item or fluid {name}")


def print_missing(solver, key):
    nearest, roots = solver.missing_for(key)
    if nearest:
        print(f"      nearest missing: {', '.join(map(describe, nearest))}")
    else:
        print("      no recipe makes it")
    if set(roots) - set(nearest) - {key}:
        print(f"      behind those: {', '.join(map(describe, roots))}")


def stale_sources(exports):
    """Files that changed after the last boot, so the exports may not match them."""
    for folder in ("kubejs", "mods"):
        for directory, _, names in os.walk(os.path.join(ROOT, folder)):
            for name in names:
                path = os.path.join(directory, name)
                if os.path.getmtime(path) > exports.saved_at():
                    yield os.path.relpath(path, ROOT)


def station_findings(exports, reach, quest_keys):
    """Returns (gates, problems) of the four vanilla stations and the forms of crafting, from the recipes
    that the boot exported."""
    crafts = factory_demand(*prices.cheapest(exports, reach))[1]
    gates = station_gates(pack_without(reach.rules), reach.kinds, quest_keys)
    problems = station_problems(gates, reach.kinds, crafts) + list(form_problems(reach, crafts, quest_keys))
    problems += list(machine_gate_problems(reach, crafts, quest_keys))
    problems += list(casing_line_problems(reach, crafts, {*MACHINES, *REST}))
    return gates, problems


def check(exports, reach):
    return run_pack_check(exports, reach, ROOT, read_allowlist, solve, station_findings)


def why(reach, key):
    solver = solve(reach)
    if solver.reaches(key):
        print_chain(solver, key)
        return 0
    print(f"A player cannot reach {key}.")
    print_missing(solver, key)
    return 1


def without(exports, reach, keys):
    before = solve(reach)
    for key in keys:
        if not before.reaches(key):
            print(f"FAIL: a player cannot reach {key} in the first place, so banning it shows nothing")
            return 1
    lost = before.supply.keys() - solve(reach, keys).supply.keys() - set(keys)
    quest_keys = [entry for entry in quest_tasks(read_quests(os.path.join(ROOT, "config", "ftbquests")))
                  if entry[2] in lost]
    print(f"Without {', '.join(keys)}, a player loses {len(quest_keys)} quest items:")
    print("".join(f"  {chapter} / {title}: {key}\n" for chapter, title, key in quest_keys), end="")
    facts = sorted(describe(key) for key in lost if key.startswith("@") and not key.startswith("@run"))
    print(f"and {len(facts)} abilities:")
    print("".join(f"  {fact}\n" for fact in facts), end="")
    things = sorted(key for key in lost if not key.startswith("@"))
    print(f"and {len(things)} items and fluids:")
    print("".join(f"  {key}\n" for key in things), end="")
    return 0


def form_report(reach, form):
    """Prints the quest items that a player cannot reach without the form. Returns 1 when there are none."""
    quests = list(quest_tasks(read_quests(os.path.join(ROOT, "config", "ftbquests"))))
    lost = set(lost_quest_items(reach, form, [key for _, _, key in quests]))
    print(f"Without {form}, a player loses {len(lost)} quest items:")
    for chapter, title, key in quests:
        if key in lost:
            print(f"  {chapter} / {title}: {key}")
    return int(not lost)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--why", metavar="ITEM")
    mode.add_argument("--without", metavar="ITEM", nargs="+")
    mode.add_argument("--gates", action="store_true")
    mode.add_argument("--factory", action="store_true")
    mode.add_argument("--form", choices=sorted({**FORMS, **GREGTECH_MACHINES, **MACHINE_FORMS, **GATES_TODAY}))
    options = parser.parse_args()
    exports = load_exports(ROOT)
    exports.load_recipes()
    for path in stale_sources(exports):
        print(f"WARNING: {path} is newer than the exports, so run scripts/test-server.ps1 again")
    reach = Reach(exports)
    if options.why:
        return why(reach, find_key(options.why, exports))
    if options.without:
        return without(exports, reach, [find_key(name, exports) for name in options.without])
    if options.gates:
        return 1 if print_gates(reach.rules, solve(reach), exports.items) else 0
    if options.form:
        return form_report(reach, options.form)
    if options.factory:
        cheapest = prices.cheapest(exports, reach)
        print_factory(*cheapest)
        crafts = factory_demand(*cheapest)[1]
        print_form_crafts(reach, crafts)
        print_casing_line_crafts(crafts)
        return 0
    return check(exports, reach)


if __name__ == "__main__":
    sys.exit(main())

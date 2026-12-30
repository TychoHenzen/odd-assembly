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
from itertools import chain

sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "quests"))
import prices  # noqa: E402
from checks import world  # noqa: E402
from checks.casing_line import print_crafts as print_casing_line_crafts  # noqa: E402
from checks.casing_line import problems as casing_line_problems  # noqa: E402
from checks.coil import coil_problems  # noqa: E402
from checks.exports import load_exports  # noqa: E402
from checks.factory import MACHINES, REST, factory_demand, print_factory  # noqa: E402
from checks.field_core import field_core_problems  # noqa: E402
from checks.forms import (  # noqa: E402
    FORMS,
    GATES_TODAY,
    GREGTECH_MACHINES,
    MACHINE_FORMS,
    form_problems,
    lost_quest_items,
    machine_gate_items,
    machine_gate_problems,
)
from checks.forms_report import print_form_crafts  # noqa: E402
from checks.gates import print_gates  # noqa: E402
from checks.needs import order_problems  # noqa: E402
from checks.reach import Reach, describe, print_chain  # noqa: E402
from checks.references import References, quest_problems, quest_tasks, read_quests  # noqa: E402
from checks.solver import Solver  # noqa: E402
from checks.stations import gate_lines, pack_without, station_gates, station_problems  # noqa: E402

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


def plastic_etching_problems(exports):
    """Checks the final GregTech recipes that turn plastic boards into printed boards."""
    printed_board = "gtceu:plastic_printed_circuit_board"
    bare_board = "gtceu:plastic_circuit_board"
    recipes = recipes_with_output(exports.recipes, printed_board)
    if not recipes:
        return ["no recipe etches a plastic board into a plastic printed board"]

    return list(chain.from_iterable(
        plastic_etching_recipe_problems(recipe, bare_board) for recipe in recipes
    ))


def epoxy_board_problems(exports):
    """Checks that imbued slates are charged once, when bare epoxy boards are made."""
    bare_board = "gtceu:epoxy_circuit_board"
    infused_slate = "bloodmagic:infusedslate"
    bare_recipes = [
        recipe for recipe in exports.recipes
        if bare_board in recipe_item_names(recipe_data(recipe).get("outputs", {}))
    ]
    problems = []
    if not bare_recipes:
        problems.append("no recipe makes a bare epoxy circuit board")
    for recipe in bare_recipes:
        if infused_slate not in recipe_item_names(recipe_data(recipe).get("inputs", {})):
            problems.append(f"the bare epoxy board recipe {recipe['id']} does not take an imbued slate")

    printed_board = "gtceu:epoxy_printed_circuit_board"
    printed_recipes = recipes_with_output(exports.recipes, printed_board)
    if not printed_recipes:
        problems.append("no recipe etches an epoxy board into a printed epoxy board")
    for recipe in printed_recipes:
        input_names = recipe_item_names(recipe_data(recipe).get("inputs", {}))
        if bare_board not in input_names:
            problems.append(f"the printed epoxy board recipe {recipe['id']} does not take a bare epoxy board")
        if any("slate" in name for name in input_names):
            problems.append(f"the printed epoxy board recipe {recipe['id']} takes a slate")
    return problems


def ev_terrasteel_problems(exports):
    """Checks every EV emitter and sensor recipe for its Terrasteel gate."""
    problems = []
    terrasteel = "botania:terrasteel_ingot"
    for part in ("emitter", "sensor"):
        output = f"gtceu:ev_{part}"
        recipes = recipes_with_output(exports.recipes, output)
        if not recipes:
            problems.append(f"no recipe makes an EV {part}")
        for recipe in recipes:
            if terrasteel not in recipe_item_names(recipe_data(recipe).get("inputs", {})):
                problems.append(f"the EV {part} recipe {recipe['id']} does not take Terrasteel")
    return problems


def recipes_with_output(recipes, output_item):
    return [
        recipe for recipe in recipes
        if output_item in recipe_item_names(recipe_data(recipe).get("outputs", {}))
    ]


def recipe_data(recipe):
    return recipe.get("json", recipe)


def plastic_etching_recipe_problems(recipe, bare_board):
    input_names = recipe_item_names(recipe_data(recipe).get("inputs", {}))
    problems = []
    if bare_board not in input_names:
        problems.append(f"the plastic printed-board recipe {recipe['id']} does not take a bare plastic board")
    if any("slate" in name for name in input_names):
        problems.append(f"the plastic printed-board recipe {recipe['id']} takes a slate")
    return problems


def recipe_item_names(value):
    """Finds item and tag names inside GregTech's sized and wrapped recipe ingredients."""
    names = set()
    pending = [value]
    while pending:
        current = pending.pop()
        names.update(recipe_value_names(current))
        pending.extend(recipe_children(current))
    return names


def recipe_value_names(value):
    if not isinstance(value, dict):
        return set()
    return {
        value[key] for key in ("item", "tag")
        if isinstance(value.get(key), str)
    }


def recipe_children(value):
    if isinstance(value, dict):
        return value.values()
    if isinstance(value, list):
        return value
    return ()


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
    allowed = read_allowlist()
    used = set()
    # Each problem is one line of text and the ID an allowlist entry would name.
    problems = [(text, None) for text in reach.problems]
    problems += [(f"the exporter could not write the recipe {name}", name) for name in exports.unwritten_recipes]

    references = References(exports)
    references.check_scripts(os.path.join(ROOT, "kubejs"))
    quests = read_quests(os.path.join(ROOT, "config", "ftbquests"))
    problems += [(text, None) for text in references.problems + list(quest_problems(quests, exports))]
    problems.extend((text, None) for text in plastic_etching_problems(exports))
    problems.extend((text, None) for text in epoxy_board_problems(exports))
    problems.extend((text, None) for text in ev_terrasteel_problems(exports))
    quest_keys = {key for _, _, key in quest_tasks(quests)}
    problems += [(text, None) for text in coil_problems(reach.rules)]
    problems += [(text, None) for text in field_core_problems(reach.rules)]
    gates, station_trouble = station_findings(exports, reach, quest_keys)
    problems += [(text, None) for text in station_trouble]
    problems += [(f"a script removed the recipe {name}, but GregTech put it back", name)
                 for name in references.failed_removals()]

    print(f"IDs: checked the scripts in kubejs/ and {len(quests)} quest files")
    if references.unchecked:
        print(f"  {references.unchecked} IDs built from template strings are left to the server boot")

    for kind, count in reach.no_adapter.most_common():
        print(f"WARNING: no adapter for the recipe type {kind}, so its {count} recipes do not count")

    solver = solve(reach)
    print(f"Reachable: {sum(key in solver.supply for key in exports.items)} of {len(exports.items)} items")
    print("Stations:")
    for line in gate_lines(gates):
        print(f"  {line}")
    print("GregTech machine gate evidence:")
    for form, item_key in machine_gate_items(reach, quest_keys).items():
        print(f"  {form}: {item_key}")
    print("Quest items:")
    for chapter, title, key in quest_tasks(quests):
        if solver.reaches(key):
            print(f"  ok  {chapter} / {title}: {key}")
        elif key in exports.items or key.startswith("fluid:"):
            print(f"  NO  {chapter} / {title}: {key}")
            print_missing(solver, key)
            problems.append((f"the quest {chapter} / {title} needs {key}, which a player cannot reach", key))

    problems += [(text, None) for text in order_problems(quests, solver, world.START)]

    open_problems = []
    for text, name in problems:
        words = {name} if name else {word.strip(",") for word in text.split()}
        matches = words & allowed.keys()
        used |= matches
        if not matches:
            open_problems.append(text)
    open_problems += [f"allowlist.txt line {allowed[name]}: {name} matches no problem, so delete it"
                      for name in allowed.keys() - used]
    if open_problems:
        print("Problems:")
        print("\n".join(f"  {text}" for text in open_problems))
        print(f"FAIL: {len(open_problems)} problems, {len(used)} accepted exceptions")
        return 1
    print(f"PASS: no problems, {len(used)} accepted exceptions")
    return 0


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

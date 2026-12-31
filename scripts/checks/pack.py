"""Runs the pack-wide recipe and quest checks."""
import os

from . import world
from .coil import coil_problems
from .ev import epoxy_board_problems, ev_terrasteel_problems, plastic_etching_problems
from .field_core import field_core_problems
from .forms import machine_gate_items
from .needs import order_problems
from .pack_report import report_problems
from .reach import describe
from .references import References, quest_problems, quest_tasks, read_quests
from .stations import gate_lines


def check(exports, reach, root, read_allowlist, solve, station_findings):
    allowed = read_allowlist()
    references, quests, problems, gates = collect_problems(exports, reach, root, station_findings)
    solver = solve(reach)
    print_check_summary(exports, reach, references, quests, solver, gates)
    problems.extend(quest_reach_problems(quests, solver, exports))
    problems.extend((text, None) for text in order_problems(quests, solver, world.START))
    return report_problems(problems, allowed)


def collect_problems(exports, reach, root, station_findings):
    problems = [(text, None) for text in reach.problems]
    problems.extend((f"the exporter could not write the recipe {name}", name)
                    for name in exports.unwritten_recipes)
    references = References(exports)
    references.check_scripts(os.path.join(root, "kubejs"))
    quests = read_quests(os.path.join(root, "config", "ftbquests"))
    problems.extend((text, None) for text in references.problems + list(quest_problems(quests, exports)))
    problems.extend((text, None) for text in plastic_etching_problems(exports))
    problems.extend((text, None) for text in epoxy_board_problems(exports))
    problems.extend((text, None) for text in ev_terrasteel_problems(exports))
    problems.extend((text, None) for text in coil_problems(reach.rules))
    problems.extend((text, None) for text in field_core_problems(reach.rules))
    gates, station_trouble = station_findings(exports, reach, {key for _, _, key in quest_tasks(quests)})
    problems.extend((text, None) for text in station_trouble)
    problems.extend((f"a script removed the recipe {name}, but GregTech put it back", name)
                    for name in references.failed_removals())
    return references, quests, problems, gates


def print_check_summary(exports, reach, references, quests, solver, gates):
    print(f"IDs: checked the scripts in kubejs/ and {len(quests)} quest files")
    if references.unchecked:
        print(f"  {references.unchecked} IDs built from template strings are left to the server boot")
    for kind, count in reach.no_adapter.most_common():
        print(f"WARNING: no adapter for the recipe type {kind}, so its {count} recipes do not count")
    print(f"Reachable: {sum(key in solver.supply for key in exports.items)} of {len(exports.items)} items")
    print("Stations:")
    for line in gate_lines(gates):
        print(f"  {line}")
    print("GregTech machine gate evidence:")
    quest_keys = {key for _, _, key in quest_tasks(quests)}
    for form, item_key in machine_gate_items(reach, quest_keys).items():
        print(f"  {form}: {item_key}")
    print("Quest items:")
    for chapter, title, key in quest_tasks(quests):
        if solver.reaches(key):
            print(f"  ok  {chapter} / {title}: {key}")
        elif key in exports.items or key.startswith("fluid:"):
            print(f"  NO  {chapter} / {title}: {key}")
            print_missing(solver, key)


def print_missing(solver, key):
    nearest, roots = solver.missing_for(key)
    if nearest:
        print(f"      nearest missing: {', '.join(map(describe, nearest))}")
    else:
        print("      no recipe makes it")
    if set(roots) - set(nearest) - {key}:
        print(f"      behind those: {', '.join(map(describe, roots))}")


def quest_reach_problems(quests, solver, exports):
    problems = []
    for chapter, title, key in quest_tasks(quests):
        if not solver.reaches(key) and (key in exports.items or key.startswith("fluid:")):
            problems.append((f"the quest {chapter} / {title} needs {key}, which a player cannot reach", key))
    return problems


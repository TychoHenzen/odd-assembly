"""Runs the pack-wide recipe and quest checks."""
import os
from dataclasses import dataclass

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


@dataclass
class PackCheckContext:
    exports: object
    reach: object
    root: str
    read_allowlist: object
    solve: object
    station_findings: object


def check(context):
    allowed = context.read_allowlist()
    references, quests, problems, gates = collect_problems(context)
    solver = context.solve(context.reach)
    print_check_summary(context, references, quests, solver, gates)
    problems.extend(quest_reach_problems(quests, solver, context.exports))
    problems.extend((text, None) for text in order_problems(quests, solver, world.START))
    return report_problems(problems, allowed)


def collect_problems(context):
    exports, reach = context.exports, context.reach
    references = References(exports)
    references.check_scripts(os.path.join(context.root, "kubejs"))
    quests = read_quests(os.path.join(context.root, "config", "ftbquests"))
    problems = initial_problems(exports, reach)
    problems.extend(reference_problems(references, quests, exports))
    problems.extend(recipe_problems(exports))
    problems.extend(world_recipe_problems(reach))
    gates, station_trouble = context.station_findings(exports, reach, {key for _, _, key in quest_tasks(quests)})
    problems.extend((text, None) for text in station_trouble)
    return references, quests, problems, gates


def initial_problems(exports, reach):
    return ([(text, None) for text in reach.problems]
            + [(f"the exporter could not write the recipe {name}", name) for name in exports.unwritten_recipes])


def reference_problems(references, quests, exports):
    return ([(text, None) for text in references.problems + list(quest_problems(quests, exports))]
            + [(f"a script removed the recipe {name}, but GregTech put it back", name)
               for name in references.failed_removals()])


def recipe_problems(exports):
    return ([(text, None) for text in plastic_etching_problems(exports)]
            + [(text, None) for text in epoxy_board_problems(exports)]
            + [(text, None) for text in ev_terrasteel_problems(exports)])


def world_recipe_problems(reach):
    return ([(text, None) for text in coil_problems(reach.rules)]
            + [(text, None) for text in field_core_problems(reach.rules)])


def print_check_summary(context, references, quests, solver, gates):
    print_check_header(context.exports, references, quests)
    print_reachability_summary(context.exports, context.reach, quests, solver, gates)


def print_check_header(exports, references, quests):
    print(f"IDs: checked the scripts in kubejs/ and {len(quests)} quest files")
    if references.unchecked:
        print(f"  {references.unchecked} IDs built from template strings are left to the server boot")


def print_reachability_summary(exports, reach, quests, solver, gates):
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
    print_quest_items(quests, solver, exports)


def print_quest_items(quests, solver, exports):
    for chapter, title, key in quest_tasks(quests):
        if solver.reaches(key):
            print(f"  ok  {chapter} / {title}: {key}")
            continue
        if key in exports.items or key.startswith("fluid:"):
            print(f"  NO  {chapter} / {title}: {key}")
            print_missing(solver, key)


def print_missing(solver, key):
    nearest, roots = solver.missing_for(key)
    if not nearest:
        print("      no recipe makes it")
        return
    print(f"      nearest missing: {', '.join(map(describe, nearest))}")
    if set(roots) - set(nearest) - {key}:
        print(f"      behind those: {', '.join(map(describe, roots))}")


def quest_reach_problems(quests, solver, exports):
    problems = []
    for chapter, title, key in quest_tasks(quests):
        if not solver.reaches(key) and (key in exports.items or key.startswith("fluid:")):
            problems.append((f"the quest {chapter} / {title} needs {key}, which a player cannot reach", key))
    return problems


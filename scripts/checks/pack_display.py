"""Prints the pack checker summary."""
from dataclasses import dataclass

from .forms import machine_gate_items
from .reach import describe
from .references import quest_tasks
from .stations import gate_lines


@dataclass
class ReachabilityDetails:
    quests: object
    solver: object
    gates: object


def print_check_header(exports, references, quests):
    print(f"IDs: checked the scripts in kubejs/ and {len(quests)} quest files")
    if references.unchecked:
        print(f"  {references.unchecked} IDs built from template strings are left to the server boot")


def print_reachability_summary(context, details):
    exports, reach = context.exports, context.reach
    quests, solver, gates = details.quests, details.solver, details.gates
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

"""Runs the pack-wide recipe and quest checks."""
import os
from dataclasses import dataclass

from . import world
from .coil import coil_problems
from .ev import epoxy_board_problems, ev_motor_core_problems, ev_terrasteel_problems, plastic_etching_problems
from .ev_network import ev_network_recipe_problems
from .ev_network_reach import ev_network_reachability_problems
from .field_core import field_core_problems
from .iv import fiber_board_problems
from .needs import order_problems
from .pack_display import ReachabilityDetails, print_check_header, print_reachability_summary
from .pack_report import report_problems
from .references import References, quest_problems, quest_tasks, read_quests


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
    problems.extend((text, None) for text in ev_network_reachability_problems(context.reach, context.solve))
    print_check_header(context.exports, references, quests)
    print_reachability_summary(context, ReachabilityDetails(quests, solver, gates))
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
    checks = (plastic_etching_problems, epoxy_board_problems, ev_motor_core_problems,
              ev_terrasteel_problems, ev_network_recipe_problems, fiber_board_problems)
    return [(text, None) for check_recipe in checks for text in check_recipe(exports)]


def world_recipe_problems(reach):
    return ([(text, None) for text in coil_problems(reach.rules)]
            + [(text, None) for text in field_core_problems(reach.rules)])


def quest_reach_problems(quests, solver, exports):
    problems = []
    for chapter, title, key in quest_tasks(quests):
        if not solver.reaches(key) and (key in exports.items or key.startswith("fluid:")):
            problems.append((f"the quest {chapter} / {title} needs {key}, which a player cannot reach", key))
    return problems

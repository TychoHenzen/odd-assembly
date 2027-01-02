"""Check icon spacing, visible prerequisite geometry, and chapter reading order."""

from itertools import combinations

from geometry import EPSILON, covers, cross, passes_under
from global_visibility import global_visibility_problems
from relax_geometry import shared_rays
from quest_graph import chapter_and_name as chapter_and_name
from quest_graph import needed_quests as needed_quests
from quest_graph import same_chapter_lines
from visibility import visibility_problems
from visibility_proofs import GLOBAL_PROOFS, PROOFS

# The axis a chapter reads along, and how the book words a quest that stands before its prerequisite.
READING = {"right": ("x", "left of"), "down": ("y", "above")}


def direction_of(module):
    return getattr(module, "DIRECTION", "right")


def overlap_problems(key, quests):
    for index, quest in enumerate(quests):
        for other in quests[:index]:
            if covers(quest, other):
                yield f"{key}/{quest['key']}: covers {other['key']} at drawn size"


def runs_under(needed, quest, other):
    return other is not needed and other is not quest and passes_under(needed, quest, other)


def under_problems(key, quests, lines):
    for needed, quest, _ in filter(lambda line: line[2], lines):
        yield from edge_under_problems(key, (needed, quest), quests)


def edge_under_problems(key, edge, quests):
    needed, quest = edge
    for other in quests:
        if runs_under(needed, quest, other):
            yield f"{key}/{quest['key']}: the line from {needed['key']} runs under {other['key']}"


def crossing_problems(key, lines):
    shown = [(needed, quest) for needed, quest, visible in lines if visible]
    for first, second in combinations(shown, 2):
        if cross(first, second):
            yield (f"{key}/{first[1]['key']}: the line from {first[0]['key']} crosses the line from "
                   f"{second[0]['key']} to {second[1]['key']}")


def order_problems(lines, direction):
    axis, word = READING[direction]
    for needed, quest, _ in lines:
        if quest[axis] <= needed[axis] + EPSILON:
            yield f"{quest['key']}: stands {word} or level with {needed['key']}, which it needs"


def qualified(key, problems):
    return (f"{key}/{text}" for text in problems)


def soft_direction(module):
    return getattr(module, "SOFT_DIRECTION", False) or getattr(module, "COMPACT_LAYOUT", False)


def drawing_problems(key, module, lines):
    yield from overlap_problems(key, module.QUESTS)
    yield from under_problems(key, module.QUESTS, lines)
    yield from crossing_problems(key, lines)
    if soft_direction(module):
        yield from qualified(key, shared_rays([line for line in lines if line[2]]))
        return
    yield from qualified(key, order_problems(lines, direction_of(module)))


def hidden_line_problems(key, module, lines):
    hidden = {quest["key"] for quest in module.QUESTS if quest["hide_lines"]}
    if soft_direction(module):
        yield from qualified(key, global_visibility_problems(lines, hidden, GLOBAL_PROOFS.get(key, {})))
        return
    yield from qualified(key, visibility_problems(lines, hidden, PROOFS.get(key, {})))


def chapter_problems(key, module):
    direction = direction_of(module)
    if direction not in READING:
        yield f"{key}: unknown reading direction {direction}"
        return
    lines = same_chapter_lines(key, module)
    yield from hidden_line_problems(key, module, lines)
    yield from drawing_problems(key, module, lines)


def layout_problems(modules):
    for key, module in modules.items():
        yield from chapter_problems(key, module)

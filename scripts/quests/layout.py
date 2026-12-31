"""Check icon spacing, visible prerequisite geometry, and chapter reading order."""

from itertools import combinations

from geometry import EPSILON, covers, cross, passes_under
from visibility import visibility_problems
from visibility_proofs import PROOFS

# The axis a chapter reads along, and how the book words a quest that stands before its prerequisite.
READING = {"right": ("x", "left of"), "down": ("y", "above")}


def direction_of(module):
    return getattr(module, "DIRECTION", "right")


def chapter_and_name(key, entry):
    """Turns an entry of `after`, "name" or "chapter/name", into (chapter, name), as gen_quests.dependency does."""
    return tuple(([key] + entry.split("/", 1))[-2:])


def needed_quests(key, quest, quests):
    """The quests of this chapter that the quest lists in `after`. `quests` maps (chapter, key) to a quest."""
    wanted = (chapter_and_name(key, entry) for entry in quest["after"])
    return [quests[name] for name in wanted if name in quests]


def same_chapter_lines(key, module):
    """Returns [(needed, quest, shown)] with one entry per line of the chapter."""
    quests = {(key, quest["key"]): quest for quest in module.QUESTS}
    return [(needed, quest, not quest["hide_lines"])
            for quest in module.QUESTS for needed in needed_quests(key, quest, quests)]


def overlap_problems(key, quests):
    for index, quest in enumerate(quests):
        for other in quests[:index]:
            if covers(quest, other):
                yield f"{key}/{quest['key']}: covers {other['key']} at drawn size"


def runs_under(needed, quest, other):
    return other is not needed and other is not quest and passes_under(needed, quest, other)


def under_problems(key, quests, lines):
    for needed, quest, visible in lines:
        if not visible:
            continue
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


def chapter_problems(key, module):
    direction = direction_of(module)
    if direction not in READING:
        yield f"{key}: unknown reading direction {direction}"
        return
    lines = same_chapter_lines(key, module)
    hidden = {quest["key"] for quest in module.QUESTS if quest["hide_lines"]}
    yield from qualified(key, visibility_problems(lines, hidden, PROOFS.get(key, {})))
    yield from overlap_problems(key, module.QUESTS)
    yield from under_problems(key, module.QUESTS, lines)
    yield from crossing_problems(key, lines)
    yield from qualified(key, order_problems(lines, direction))


def layout_problems(modules):
    for key, module in modules.items():
        yield from chapter_problems(key, module)

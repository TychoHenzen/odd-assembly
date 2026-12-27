"""The layout rules of the quest book, which the generator enforces for every chapter.

1. No two quest icons cover each other at the size the book draws them.
2. No line runs under a quest other than the two it joins.
3. No two lines that the book shows when the chapter opens cross. A quest with
   hide_lines=True shows the lines to its prerequisites only when the player points at
   it, so those lines count as hidden, and they may cross.
4. A chapter reads in one direction, the DIRECTION of its module: "right" (the default)
   or "down". A quest stands after every quest it needs from the same chapter, which means
   to the right of it, or below it.

A line joins the centres of two quests, and only quests of the same chapter get one.
geometry.py holds the shapes.
"""

from itertools import combinations

from geometry import EPSILON, covers, cross, passes_under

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
    for needed, quest, _ in lines:
        for other in quests:
            if runs_under(needed, quest, other):
                yield f"{key}/{quest['key']}: the line from {needed['key']} runs under {other['key']}"


def crossing_problems(key, lines):
    shown = [(needed, quest) for needed, quest, visible in lines if visible]
    for first, second in combinations(shown, 2):
        if cross(first, second):
            yield (f"{key}/{first[1]['key']}: the line from {first[0]['key']} crosses the line from "
                   f"{second[0]['key']} to {second[1]['key']}")


def unnecessary_hidden_lines(key, lines):
    shown = [(needed, quest) for needed, quest, visible in lines if visible]
    hidden = {}
    for needed, quest, visible in lines:
        if not visible:
            hidden.setdefault(quest["key"], []).append((needed, quest))
    for quest, hidden_lines in hidden.items():
        if not any(cross(line, shown_line) for line in hidden_lines for shown_line in shown):
            yield f"{key}/{quest}: hides prerequisite lines that cross nothing"


def order_problems(key, lines, direction):
    axis, word = READING[direction]
    for needed, quest, _ in lines:
        if quest[axis] <= needed[axis] + EPSILON:
            yield f"{key}/{quest['key']}: stands {word} or level with {needed['key']}, which it needs"


def chapter_problems(key, module):
    direction = direction_of(module)
    if direction not in READING:
        yield f"{key}: unknown reading direction {direction}"
        return
    lines = same_chapter_lines(key, module)
    yield from overlap_problems(key, module.QUESTS)
    yield from under_problems(key, module.QUESTS, lines)
    yield from crossing_problems(key, lines)
    yield from unnecessary_hidden_lines(key, lines)
    yield from order_problems(key, lines, direction)


def layout_problems(modules):
    for key, module in modules.items():
        yield from chapter_problems(key, module)

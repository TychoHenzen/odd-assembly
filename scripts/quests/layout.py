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
A quest is drawn as a square whose side is its size, which is 1 unless the quest sets one.
"""

DIRECTIONS = ("right", "down")
EPSILON = 1e-9


def drawn_size(quest):
    return float(quest["size"] or 1)


def direction_of(module):
    return getattr(module, "DIRECTION", "right")


def same_chapter_lines(module):
    """Returns [(needed, quest, shown)] with one entry per line of the chapter."""
    quests = {quest["key"]: quest for quest in module.QUESTS}
    return [(quests[name], quest, not quest["hide_lines"])
            for quest in module.QUESTS for name in quest["after"] if name in quests]


def covers(first, second):
    """True when the two icons touch or overlap by more than their edges."""
    reach = (drawn_size(first) + drawn_size(second)) / 2
    return abs(first["x"] - second["x"]) < reach - EPSILON and abs(first["y"] - second["y"]) < reach - EPSILON


def passes_under(start, end, quest):
    """True when the line from start to end touches the square of the quest."""
    half = drawn_size(quest) / 2
    low, high = 0.0, 1.0
    for origin, step, centre in ((start["x"], end["x"] - start["x"], quest["x"]),
                                 (start["y"], end["y"] - start["y"], quest["y"])):
        if abs(step) < EPSILON:
            if abs(origin - centre) > half + EPSILON:
                return False
            continue
        entry, leave = sorted(((centre - half - origin) / step, (centre + half - origin) / step))
        low, high = max(low, entry), min(high, leave)
    return low <= high + EPSILON


def side(a, b, c):
    """The sign of the turn from a over b to c."""
    turn = (b["x"] - a["x"]) * (c["y"] - a["y"]) - (b["y"] - a["y"]) * (c["x"] - a["x"])
    return 0 if abs(turn) < EPSILON else (1 if turn > 0 else -1)


def inside(a, b, c):
    """True when c, which lies on the line through a and b, lies between them."""
    return (min(a["x"], b["x"]) - EPSILON <= c["x"] <= max(a["x"], b["x"]) + EPSILON
            and min(a["y"], b["y"]) - EPSILON <= c["y"] <= max(a["y"], b["y"]) + EPSILON)


def cross(first, second):
    """True when two lines, each given as a pair of quests, meet anywhere but in a shared quest."""
    (a, b), (c, d) = first, second
    if {a["key"], b["key"]} & {c["key"], d["key"]}:
        return False
    one, two, three, four = side(a, b, c), side(a, b, d), side(c, d, a), side(c, d, b)
    if one != two and three != four:
        return True
    return any((turn == 0 and inside(*ends, point))
               for turn, ends, point in ((one, (a, b), c), (two, (a, b), d), (three, (c, d), a), (four, (c, d), b)))


def chapter_problems(key, module):
    quests = module.QUESTS
    lines = same_chapter_lines(module)
    direction = direction_of(module)
    if direction not in DIRECTIONS:
        yield f"{key}: unknown reading direction {direction}"
        return
    for index, quest in enumerate(quests):
        for other in quests[:index]:
            if covers(quest, other):
                yield f"{key}/{quest['key']}: covers {other['key']} at drawn size"
    for needed, quest, _ in lines:
        for other in quests:
            if other is not needed and other is not quest and passes_under(needed, quest, other):
                yield f"{key}/{quest['key']}: the line from {needed['key']} runs under {other['key']}"
    shown = [(needed, quest) for needed, quest, visible in lines if visible]
    for index, first in enumerate(shown):
        for second in shown[index + 1:]:
            if cross(first, second):
                yield (f"{key}/{first[1]['key']}: the line from {first[0]['key']} crosses the line from "
                       f"{second[0]['key']} to {second[1]['key']}")
    axis = "x" if direction == "right" else "y"
    word = "left of" if direction == "right" else "above"
    for needed, quest, _ in lines:
        if quest[axis] <= needed[axis] + EPSILON:
            yield f"{key}/{quest['key']}: stands {word} or level with {needed['key']}, which it needs"


def layout_problems(modules):
    for key, module in modules.items():
        yield from chapter_problems(key, module)

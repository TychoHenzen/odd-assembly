"""The shapes of the quest book: icons as squares and lines between their centres.

A quest is drawn as a square whose side is its size, which is 1 unless the quest sets one.
A line joins the centres of two quests. layout.py builds its rules on these tests.
"""

EPSILON = 1e-9
# A line is drawn about a tenth of a unit wide, so one that clears an icon by less than that touches it.
LINE_CLEARANCE = 0.1


def drawn_size(quest):
    return float(quest["size"] or 1)


def covers(first, second):
    """True when the two icons touch or overlap by more than their edges."""
    reach = (drawn_size(first) + drawn_size(second)) / 2
    return abs(first["x"] - second["x"]) < reach - EPSILON and abs(first["y"] - second["y"]) < reach - EPSILON


def passes_under(start, end, quest):
    """True when the line from start to end touches the square of the quest, or comes within LINE_CLEARANCE of it."""
    half = drawn_size(quest) / 2 + LINE_CLEARANCE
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
    return (turn > EPSILON) - (turn < -EPSILON)


def inside(a, b, c):
    """True when c, which lies on the line through a and b, lies between them."""
    return (min(a["x"], b["x"]) - EPSILON <= c["x"] <= max(a["x"], b["x"]) + EPSILON
            and min(a["y"], b["y"]) - EPSILON <= c["y"] <= max(a["y"], b["y"]) + EPSILON)


def on_line(line, point):
    """True when the point lies on the line, which is a pair of quests, between them."""
    return side(*line, point) == 0 and inside(*line, point)


def separates(first, second):
    """True when each line has the two ends of the other on its two sides."""
    (a, b), (c, d) = first, second
    return side(a, b, c) != side(a, b, d) and side(c, d, a) != side(c, d, b)


def cross(first, second):
    """True when two lines, each given as a pair of quests, meet anywhere but in a shared quest."""
    (a, b), (c, d) = first, second
    if {a["key"], b["key"]} & {c["key"], d["key"]}:
        return False
    return separates(first, second) or any(
        on_line(line, point) for line, point in ((first, c), (first, d), (second, a), (second, b)))

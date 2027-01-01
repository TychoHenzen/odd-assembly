"""Identify translation groups without breaking cardinal and diagonal links."""
from geometry import EPSILON
from relax_geometry import angle_penalty

DIRECTIONS = ((1, 0), (0, 1), (1, 1), (1, -1))


def constrained_links(quests, edges, direction):
    dx, dy = direction
    neighbors = {q["key"]: set() for q in quests}
    for first, second, _ in edges:
        x = second["x"] - first["x"]
        y = second["y"] - first["y"]
        if angle_penalty(first, second) != 2 and abs(x * dy - y * dx) > EPSILON:
            a, b = first["key"], second["key"]
            neighbors[a].add(b)
            neighbors[b].add(a)
    return neighbors


def component(neighbors, seed):
    pending = [seed]
    group = {seed}
    while pending:
        fresh = neighbors[pending.pop()] - group
        group.update(fresh)
        pending.extend(sorted(fresh))
    return group


def components(quests, edges, direction):
    """Only constrain links whose aligned direction a translation would break."""
    neighbors = constrained_links(quests, edges, direction)
    unseen = set(neighbors)
    while unseen:
        group = component(neighbors, min(unseen))
        unseen -= group
        if len(group) < len(quests):
            yield group


def boundary(edges, group):
    for first, second, _ in edges:
        left, right = first["key"] in group, second["key"] in group
        if left == right:
            continue
        if left:
            first, second = second, first
        yield first, second


def line_shifts(first, second, direction):
    dx, dy = direction
    x = second["x"] - first["x"]
    y = second["y"] - first["y"]
    for coefficient, difference in ((dx, x), (dy, y), (dx - dy, x - y), (dx + dy, x + y)):
        if coefficient:
            yield -difference / coefficient


def shifts(edges, group, direction):
    """Solve each boundary link's exact axis/diagonal equation for translation."""
    values = {-.5, -.25, .25, .5, -1, 1, -2, 2}
    for first, second in boundary(edges, group):
        values.update(line_shifts(first, second, direction))
    return sorted(value for value in values if EPSILON < abs(value) <= 10)

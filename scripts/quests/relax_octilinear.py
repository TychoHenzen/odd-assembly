"""Coordinate translations preserving existing cardinal and 45-degree lines."""
from geometry import EPSILON
from relax_geometry import angle_penalty, clearance_penalty, metrics
from relax_groups import DIRECTIONS, components, shifts


def priority(quests, edges, soft_axis):
    width, height, longest, total = metrics(quests, edges)
    angles = [angle_penalty(a, b) for a, b, _ in edges]
    backward = sum(max(0, a[soft_axis] - b[soft_axis]) for a, b, _ in edges)
    compactness = 6 * (width + height) + 6 * longest + total * .4
    spacing = clearance_penalty(quests)
    return 200 * angles.count(2) + 10 * angles.count(1) + compactness + backward * .5 + spacing * 1000


def translate(points, direction, shift):
    dx, dy = direction
    for quest, (x, y) in points:
        quest["x"], quest["y"] = x + dx * shift, y + dy * shift


def group_points(quests, group):
    return [(q, (q["x"], q["y"])) for q in quests if q["key"] in group]


def moves(layout):
    quests, edges = layout.module.QUESTS, layout.edges
    for direction in DIRECTIONS:
        for group in components(quests, edges, direction):
            points = group_points(quests, group)
            for shift in shifts(edges, group, direction):
                yield points, direction, shift


def within_limits(layout, limit):
    actual = metrics(layout.module.QUESTS, layout.edges)
    return all(value <= bound + EPSILON for value, bound in zip(actual, limit, strict=True))


def best_shift(layout, admissible, limit):
    quests, edges = layout.module.QUESTS, layout.edges
    best = priority(quests, edges, layout.soft_axis)
    selected = None
    for move in moves(layout):
        translate(*move)
        score = priority(quests, edges, layout.soft_axis)
        if score < best - EPSILON and within_limits(layout, limit) and admissible(layout):
            best, selected = score, move
        translate(move[0], move[1], 0)
    return selected


def snap(layout, admissible):
    """Only soft-direction chapters opt in; preserve all actual drawing checks."""
    if not layout.soft_axis:
        return
    # Do not gain angle points through unbounded canvas or perimeter growth.
    limit = tuple(value * 1.10 for value in metrics(layout.module.QUESTS, layout.edges))
    for _ in range(100):
        selected = best_shift(layout, admissible, limit)
        if selected is None:
            break
        translate(*selected)

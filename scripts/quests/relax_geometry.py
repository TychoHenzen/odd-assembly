"""Geometry and spacing helpers for the opt-in quest layout proposal."""
from itertools import combinations
from math import hypot
from statistics import median

from geometry import EPSILON, drawn_size, side

def incidence(edges):
    result = {}
    for first, second, _ in edges:
        result.setdefault(first["key"], []).append((first, second))
        result.setdefault(second["key"], []).append((second, first))
    return result

def overlaps(pivot, first, second):
    dot = sum((first[a] - pivot[a]) * (second[a] - pivot[a]) for a in ("x", "y"))
    return dot > EPSILON and side(pivot, first, second) == 0

def shared_rays(edges):
    pairs = (pair for spokes in incidence(edges).values() for pair in combinations(spokes, 2))
    for (pivot, first), (_, second) in pairs:
        if overlaps(pivot, first, second):
            yield f'{pivot["key"]}: overlapping rays to {first["key"]} and {second["key"]}'

def metrics(quests, edges):
    spans = [max(q[a] + drawn_size(q) / 2 for q in quests) -
             min(q[a] - drawn_size(q) / 2 for q in quests) for a in ("x", "y")]
    lengths = [hypot(a["x"] - b["x"], a["y"] - b["y"]) for a, b, _ in edges]
    return (*spans, max(lengths, default=0), sum(lengths))


def report_metrics(quests, edges):
    lengths = [hypot(a["x"] - b["x"], a["y"] - b["y"]) for a, b, _ in edges]
    counts = {"axis_aligned": 0, "diagonal_45_degree": 0, "arbitrary": 0}
    for first, second, _ in edges:
        dx = abs(first["x"] - second["x"])
        dy = abs(first["y"] - second["y"])
        if min(dx, dy) < EPSILON:
            counts["axis_aligned"] += 1
        elif abs(dx - dy) < EPSILON:
            counts["diagonal_45_degree"] += 1
        else:
            counts["arbitrary"] += 1

    parent = {quest["key"]: quest["key"] for quest in quests}

    def find(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for first, second, _ in edges:
        parent[find(first["key"])] = find(second["key"])
    components = {}
    for key in parent:
        root = find(key)
        components[root] = components.get(root, 0) + 1

    nearest = []
    for quest in quests:
        distances = [hypot(quest["x"] - other["x"], quest["y"] - other["y"])
                     for other in quests if other is not quest]
        if distances:
            nearest.append(min(distances))

    total_edges = len(edges)
    return {
        "median_visible_edge_length": median(lengths) if lengths else 0,
        "component_sizes": sorted(components.values(), reverse=True),
        "edge_angle_counts": counts,
        "edge_angle_shares": {
            angle: count / total_edges if total_edges else 0
            for angle, count in counts.items()
        },
        "nearest_neighbor_spacing": {
            "minimum": min(nearest, default=0),
            "median": median(nearest) if nearest else 0,
        },
    }


def roomy(quests, edges, forward):
    if forward and any(b[forward] - a[forward] < 1.5 - EPSILON for a, b, _ in edges):
        return False
    return all(
        max(abs(a["x"] - b["x"]), abs(a["y"] - b["y"]))
        >= (drawn_size(a) + drawn_size(b)) / 2 + 0.25 - EPSILON
        for a, b in combinations(quests, 2)
    )

def angle_penalty(a, b):
    dx, dy = abs(a["x"] - b["x"]), abs(a["y"] - b["y"])
    if min(dx, dy) < EPSILON:
        return 0
    if abs(dx - dy) < EPSILON:
        return 1
    return 2


def cost(quests, edges, soft_axis=None):
    width, height, longest, total = metrics(quests, edges)
    jog = sum(min(abs(a["x"] - b["x"]), abs(a["y"] - b["y"])) for a, b, _ in edges)
    if soft_axis:
        angle = sum(angle_penalty(a, b) for a, b, _ in edges)
        backward = sum(max(0, a[soft_axis] - b[soft_axis]) for a, b, _ in edges)
        return 3 * (width + height) + 2 * longest + total + angle + backward / 4
    return 3 * (width + height) + 2 * longest + total + jog / 2

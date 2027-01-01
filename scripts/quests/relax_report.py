"""Measurements for proposed quest layouts."""
from math import hypot
from statistics import median

from geometry import EPSILON


def angle_type(first, second):
    dx = abs(first["x"] - second["x"])
    dy = abs(first["y"] - second["y"])
    if min(dx, dy) < EPSILON:
        return "axis_aligned"
    if abs(dx - dy) < EPSILON:
        return "diagonal_45_degree"
    return "arbitrary"


def edge_angle_counts(edges):
    counts = {"axis_aligned": 0, "diagonal_45_degree": 0, "arbitrary": 0}
    for first, second, _ in edges:
        counts[angle_type(first, second)] += 1
    return counts


def component_sizes(quests, edges):
    parents = {quest["key"]: quest["key"] for quest in quests}

    def find(key):
        while parents[key] != key:
            parents[key] = parents[parents[key]]
            key = parents[key]
        return key

    for first, second, _ in edges:
        parents[find(first["key"])] = find(second["key"])

    sizes = {}
    for key in parents:
        root = find(key)
        sizes[root] = sizes.get(root, 0) + 1
    return sorted(sizes.values(), reverse=True)


def nearest_neighbor_spacing(quests):
    if len(quests) < 2:
        return {"minimum": 0, "median": 0}

    nearest = []
    for quest in quests:
        distances = (
            hypot(quest["x"] - other["x"], quest["y"] - other["y"])
            for other in quests
            if other is not quest
        )
        nearest.append(min(distances))
    return {"minimum": min(nearest), "median": median(nearest)}


def report_metrics(quests, edges):
    lengths = [hypot(first["x"] - second["x"], first["y"] - second["y"])
               for first, second, _ in edges]
    counts = edge_angle_counts(edges)
    total_edges = len(edges)
    return {
        "median_visible_edge_length": median(lengths) if lengths else 0,
        "component_sizes": component_sizes(quests, edges),
        "edge_angle_counts": counts,
        "edge_angle_shares": {
            angle: count / max(1, total_edges)
            for angle, count in counts.items()
        },
        "nearest_neighbor_spacing": nearest_neighbor_spacing(quests),
    }

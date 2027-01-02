"""Measurements for proposed quest layouts."""
from itertools import combinations
from math import hypot
from statistics import median

from geometry import drawn_size
from relax_angles import angle_metrics
from relax_components import components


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


def minimum_icon_clearance(quests):
    clearances = (
        max(abs(first["x"] - second["x"]), abs(first["y"] - second["y"]))
        - (drawn_size(first) + drawn_size(second)) / 2
        for first, second in combinations(quests, 2)
    )
    return min(clearances, default=0)


def coordinate_edge(quest, axis, sign):
    return quest[axis] + sign * (quest.get("size") or 1) / 2


def layout_bounds(quests):
    return {
        axis: max(coordinate_edge(quest, axis, 1) for quest in quests)
        - min(coordinate_edge(quest, axis, -1) for quest in quests)
        for axis in ("x", "y")
    }


def edge_length_metrics(edges):
    lengths = [hypot(first["x"] - second["x"], first["y"] - second["y"]) for first, second, _ in edges]
    return {
        "longest": max(lengths, default=0),
        "median": median(lengths or [0]),
        "total": sum(lengths),
    }


def report_metrics(quests, edges):
    lengths = edge_length_metrics(edges)
    groups = components(quests, edges)
    return {
        "bounds": layout_bounds(quests),
        "edge_lengths": lengths,
        "median_visible_edge_length": lengths["median"],
        "component_sizes": [len(group) for group in groups],
        "component_memberships": groups,
        **angle_metrics(edges),
        "nearest_neighbor_spacing": nearest_neighbor_spacing(quests),
        "minimum_icon_clearance": minimum_icon_clearance(quests),
        "hidden_line_count": sum(bool(quest.get("hide_lines", False)) for quest in quests),
    }

"""Measurements for proposed quest layouts."""
from itertools import combinations
from math import hypot
from statistics import median

from geometry import drawn_size
from relax_angles import angle_metrics
from relax_components import components
from relax_planarity import certified_planarity, planar_drawing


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
    return min((icon_clearance(first, second) for first, second in combinations(quests, 2)), default=0)


def icon_clearance(first, second):
    distance = max(abs(first["x"] - second["x"]), abs(first["y"] - second["y"]))
    return distance - (drawn_size(first) + drawn_size(second)) / 2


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


def component_metrics(quests, edges):
    groups = components(quests, edges)
    return {"component_sizes": [len(group) for group in groups], "component_memberships": groups}


def spacing_metrics(quests):
    return {
        "nearest_neighbor_spacing": nearest_neighbor_spacing(quests),
        "minimum_icon_clearance": minimum_icon_clearance(quests),
    }


def hidden_counts(edges):
    hidden = [line for line in edges if not line[2]]
    return {
        "hidden_line_count": len(hidden),
        "hidden_target_count": len({second["key"] for _, second, _ in hidden}),
    }


def report_metrics(quests, edges, proof=()):
    shown = [line for line in edges if line[2]]
    lengths = edge_length_metrics(shown)
    return {
        "bounds": layout_bounds(quests),
        "edge_lengths": lengths,
        "median_visible_edge_length": lengths["median"],
        "planar": certified_planarity(quests, edges, proof),
        "visible_crossing_free": planar_drawing(edges),
        **component_metrics(quests, shown),
        **angle_metrics(shown),
        **spacing_metrics(quests),
        **hidden_counts(edges),
    }

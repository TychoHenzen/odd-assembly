"""Measurements for proposed quest layouts."""
from itertools import combinations
from math import hypot
from statistics import median

from geometry import cross, drawn_size, on_line
from relax_angles import angle_metrics
from relax_components import components
from relax_geometry import shared_rays


def planar_drawing(edges):
    visible = [(first, second) for first, second, is_visible in edges if is_visible]
    return not any(
        cross(first, second)
        for index, first in enumerate(visible)
        for second in visible[index + 1:]
    )


def vertex_on_another_edge(quests, edges):
    return any(
        on_line((first, second), quest)
        for first, second, _ in edges for quest in quests
        if quest["key"] not in (first["key"], second["key"])
    )


def full_graph_planarity(quests, edges):
    """A complete straight-line embedding proves planarity; a bad drawing does not disprove it."""
    if any(not visible for _, _, visible in edges) or any(q.get("hide_lines", False) for q in quests):
        return None
    if not planar_drawing(edges) or any(shared_rays(edges)):
        return None
    distinct = len({(q["x"], q["y"]) for q in quests}) == len(quests)
    return True if distinct and not vertex_on_another_edge(quests, edges) else None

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


def report_metrics(quests, edges):
    lengths = edge_length_metrics(edges)
    return {
        "bounds": layout_bounds(quests),
        "edge_lengths": lengths,
        "median_visible_edge_length": lengths["median"],
        "planar": full_graph_planarity(quests, edges),
        "visible_crossing_free": planar_drawing(edges),
        **component_metrics(quests, edges),
        **angle_metrics(edges),
        **spacing_metrics(quests),
        "hidden_line_count": sum(bool(quest.get("hide_lines", False)) for quest in quests),
    }

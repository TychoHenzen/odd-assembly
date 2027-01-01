"""Measurements for proposed quest layouts."""
from math import atan2, degrees, hypot
from statistics import median

from geometry import EPSILON, drawn_size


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

def component_memberships(quests, edges):
    memberships = {}
    for quest in quests:
        memberships.setdefault(find_component(quest["key"], edges), []).append(quest["key"])
    return sorted((sorted(members) for members in memberships.values()), key=lambda group: (-len(group), group))

def find_component(key, edges):
    pending = [key]
    found = {key}
    while pending:
        current = pending.pop()
        for first, second, _ in edges:
            if first["key"] == current:
                neighbor = second["key"]
            elif second["key"] == current:
                neighbor = first["key"]
            else:
                continue
            if neighbor not in found:
                found.add(neighbor)
                pending.append(neighbor)
    return min(found)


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

def angular_deviation(first, second):
    angle = degrees(atan2(abs(second["y"] - first["y"]), abs(second["x"] - first["x"])))
    nearest = round(angle / 45) * 45
    return abs(angle - nearest)

def minimum_icon_clearance(quests):
    return min(
        max(abs(first["x"] - second["x"]), abs(first["y"] - second["y"]))
        - (drawn_size(first) + drawn_size(second)) / 2
        for index, first in enumerate(quests)
        for second in quests[:index]
    ) if len(quests) > 1 else 0


def report_metrics(quests, edges):
    lengths = [hypot(first["x"] - second["x"], first["y"] - second["y"])
               for first, second, _ in edges]
    counts = edge_angle_counts(edges)
    deviations = [angular_deviation(first, second) for first, second, _ in edges]
    total_edges = len(edges)
    return {
        "bounds": {
            "width": max(q["x"] + (q.get("size") or 1) / 2 for q in quests)
                     - min(q["x"] - (q.get("size") or 1) / 2 for q in quests),
            "height": max(q["y"] + (q.get("size") or 1) / 2 for q in quests)
                      - min(q["y"] - (q.get("size") or 1) / 2 for q in quests),
        },
        "edge_lengths": {
            "longest": max(lengths, default=0),
            "median": median(lengths or [0]),
            "total": sum(lengths),
        },
        "median_visible_edge_length": median(lengths or [0]),
        "component_sizes": component_sizes(quests, edges),
        "component_memberships": component_memberships(quests, edges),
        "edge_angle_counts": counts,
        "edge_angle_shares": {
            angle: count / max(1, total_edges)
            for angle, count in counts.items()
        },
        "within_10_degree_share": sum(deviation <= 10 for deviation in deviations) / max(1, total_edges),
        "median_angular_deviation_degrees": median(deviations or [0]),
        "nearest_neighbor_spacing": nearest_neighbor_spacing(quests),
        "minimum_icon_clearance": minimum_icon_clearance(quests),
        "hidden_line_count": sum(bool(quest.get("hide_lines", False)) for quest in quests),
    }

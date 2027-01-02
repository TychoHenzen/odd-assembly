"""Distinguish a proven planar graph from the crossing status of its current drawing."""
from itertools import combinations

from geometry import cross, on_line
from global_visibility import incoming, valid_witness, visible
from relax_geometry import shared_rays


def planar_drawing(edges):
    visible = ((first, second) for first, second, shown in edges if shown)
    return not any(cross(first, second) for first, second in combinations(visible, 2))


def vertex_on_another_edge(quests, edges):
    return any(
        on_line((first, second), quest)
        for first, second, _ in edges for quest in quests
        if quest["key"] not in (first["key"], second["key"])
    )


def all_edges_shown(quests, edges):
    return all(shown for _, _, shown in edges) and not any(q.get("hide_lines", False) for q in quests)


def distinct_positions(quests):
    return len({(q["x"], q["y"]) for q in quests}) == len(quests)


def non_intersecting_edges(edges):
    return planar_drawing(edges) and not any(shared_rays(edges))


def full_graph_planarity(quests, edges):
    """A complete straight-line embedding proves planarity; a bad drawing does not disprove it."""
    if not all_edges_shown(quests, edges):
        return None
    if not non_intersecting_edges(edges):
        return None
    if not distinct_positions(quests) or vertex_on_another_edge(quests, edges):
        return None
    return True


def certified_planarity(quests, edges, paths):
    groups = incoming(edges)
    if paths and valid_witness(paths, visible(groups, ())):
        return False
    return full_graph_planarity(quests, edges)

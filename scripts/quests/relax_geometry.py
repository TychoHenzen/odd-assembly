"""Geometry and spacing helpers for the opt-in quest layout proposal."""
from itertools import combinations
from math import hypot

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

def roomy(quests, edges, forward):
    if any(b[forward] - a[forward] < 1.5 - EPSILON for a, b, _ in edges):
        return False
    return all(
        max(abs(a["x"] - b["x"]), abs(a["y"] - b["y"]))
        >= (drawn_size(a) + drawn_size(b)) / 2 + 0.25 - EPSILON
        for a, b in combinations(quests, 2)
    )

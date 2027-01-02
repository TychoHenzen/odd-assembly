"""Verify global whole-target minimum hiding by branching on real forbidden subdivisions."""
from itertools import chain, pairwise

from visibility import component, edge, obstruction


def incoming(lines):
    groups = {}
    for parent, child, _ in lines:
        groups.setdefault(child["key"], set()).add(edge(parent["key"], child["key"]))
    return groups


def visible(groups, removed):
    return set().union(*(links for target, links in groups.items() if target not in removed))


def score(groups, removed):
    return sum(len(groups[target]) for target in removed), len(removed)


def connected(full, shown):
    return all(b in component(a, shown) for a, b in map(tuple, full))


def witness_segments(paths):
    pairs = chain.from_iterable(map(pairwise, map(str.split, paths)))
    return {edge(a, b) for a, b in pairs}


def witness_targets(groups, removed, paths):
    segments = witness_segments(paths)
    return {target for target, links in groups.items() if target not in removed and links & segments}


def cheaper_connected(groups, removed, limit):
    return score(groups, removed) < limit and connected(visible(groups, ()), visible(groups, removed))


def valid_witness(paths, shown):
    return paths and obstruction(paths, shown)


def next_choices(groups, removed, paths):
    return (removed | {target} for target in sorted(witness_targets(groups, removed, paths)))


def cheaper_problems(groups, limit, proofs):
    """Every cheaper connected removal must hit a verified Kuratowski witness."""
    pending, visited = [frozenset()], set()
    while pending:
        removed = pending.pop()
        if removed in visited:
            continue
        visited.add(removed)
        if not cheaper_connected(groups, removed, limit):
            continue  # Removing more links cannot reconnect an original component.
        paths = proofs.get(tuple(sorted(removed)), ())
        if not valid_witness(paths, visible(groups, removed)):
            yield f"cheaper hiding choice {sorted(removed)} lacks a valid global nonplanarity proof"
            continue
        pending.extend(next_choices(groups, removed, paths))


def global_visibility_problems(lines, hidden, proofs):
    """Use a geometric embedding for the upper bound, certificate search for the lower bound."""
    groups = incoming(lines)
    if hidden - groups.keys():
        yield "hidden targets without local prerequisite lines"
        return
    full = visible(groups, ())
    if not connected(full, visible(groups, hidden)):
        yield "hidden lines disconnect an original component"
    yield from cheaper_problems(groups, score(groups, hidden), proofs)

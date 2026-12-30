"""Certify a fixed planar rotation that cannot have forward-only edges."""

from itertools import combinations


def connected(graph, removed):
    remaining = set(graph) - set(removed)
    pending = [next(iter(remaining))]
    seen = set(pending)
    while pending:
        new = set(graph[pending.pop()]) & remaining - seen
        pending.extend(new)
        seen.update(new)
    return seen == remaining


def rigid_graph(graph):
    """Whitney uniqueness requires a simple 3-connected planar graph."""
    return len(graph) >= 4 and all(
        connected(graph, removed) for removed in combinations(graph, 2)
    )


def orbit_count(rotation):
    darts = {(a, b) for a, neighbors in rotation.items() for b in neighbors}
    pending = set(darts)
    faces = 0
    while pending:
        a, b = next(iter(pending))
        faces += 1
        while (a, b) in pending:
            pending.remove((a, b))
            ring = rotation[b]
            a, b = b, ring[(ring.index(a) + 1) % len(ring)]
    return faces, len(darts) // 2


def planar_rotation(graph, rotation):
    if set(graph) != set(rotation):
        return False
    if not all(set(rotation[a]) == set(graph[a]) and len(rotation[a]) == len(graph[a])
               for a in graph):
        return False
    faces, edges = orbit_count(rotation)
    return len(graph) - edges + faces == 2


def first_neighbors(paths, junction):
    neighbors = {}
    for path in paths:
        if path[0] == junction:
            neighbors[path[-1]] = path[1]
        elif path[-1] == junction:
            neighbors[path[0]] = path[-2]
    return neighbors


def alternating(paths, certificate, directed):
    junction = certificate["junction"]
    rotation = certificate["rotation"]
    neighbors = first_neighbors(paths, junction)
    ring = rotation.get(junction, ())
    if set(neighbors) != set(ring) or not ring:
        return False
    incoming = [(neighbors[n], junction) in directed for n in ring]
    # A monotone drawing puts all incoming edges in one half-plane and
    # outgoing edges in the other, so their cyclic colors change at most twice.
    return sum(a != b for a, b in zip(incoming, incoming[1:] + incoming[:1])) >= 4


def skeleton(paths):
    graph = {}
    for path in paths:
        a, b = path[0], path[-1]
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)
    return graph


def directed_obstruction(paths, certificate, directed):
    """Paths have already passed the subdivision/segment checks."""
    graph = skeleton(paths)
    rotation = certificate["rotation"]
    return (rigid_graph(graph) and planar_rotation(graph, rotation)
            and alternating(paths, certificate, directed))

"""Verify why hover-only prerequisite lines are unavoidable, not just inconvenient."""

from itertools import chain, combinations, pairwise, product

from directed_visibility import directed_obstruction

def edge(a, b):
    return frozenset((a, b))

def simple_paths(paths):
    return all(len(path) >= 2 and len(set(path)) == len(path) for path in paths)

def disjoint_interiors(paths, branches):
    interiors = list(chain.from_iterable(path[1:-1] for path in paths))
    return len(set(interiors)) == len(interiors) and not branches.intersection(interiors)

def bipartite(branches, ends):
    first = min(branches)
    right = {b for b in branches if edge(first, b) in ends}
    return len(right) == 3 and ends == {edge(a, b) for a, b in product(branches - right, right)}

def kuratowski_graph(branches, ends):
    if len(branches) == 5:
        return ends == {edge(a, b) for a, b in combinations(branches, 2)}
    return len(branches) == 6 and bipartite(branches, ends)

def has_segments(paths, edges):
    segments = {edge(a, b) for a, b in chain.from_iterable(map(pairwise, paths))}
    return segments <= edges

def has_forbidden_subdivision(paths):
    ends = {edge(path[0], path[-1]) for path in paths}
    branches = set().union(*ends)
    return (len(ends) == len(paths) and disjoint_interiors(paths, branches)
            and kuratowski_graph(branches, ends))

def obstruction(paths, edges):
    """Check a subdivision of K5 or K3,3 using only real prerequisite edges."""
    parts = list(map(str.split, paths))
    return simple_paths(parts) and has_forbidden_subdivision(parts) and has_segments(parts, edges)

def adjacent(node, edges):
    return set().union(*(link - {node} for link in edges if node in link))

def component(start, edges):
    reached = {start}
    pending = [start]
    while pending:
        new = adjacent(pending.pop(), edges) - reached
        reached.update(new)
        pending.extend(new)
    return reached

def hidden_parents(target, lines):
    return {parent["key"] for parent, child, shown in lines if not shown and child["key"] == target}

def valid_subdivision(paths, edges):
    ends = {edge(path[0], path[-1]) for path in paths}
    branches = set().union(*ends)
    return (len(ends) == len(paths) and disjoint_interiors(paths, branches)
            and has_segments(paths, edges))

def strict_obstruction(certificate, edges, directed):
    if not isinstance(certificate, dict):
        return obstruction(certificate, edges)
    paths = list(map(str.split, certificate["paths"]))
    if not paths or not simple_paths(paths):
        return False
    return valid_subdivision(paths, edges) and directed_obstruction(paths, certificate, directed)

def target_problems(target, edges, evidence):
    parents, visible, directed = edges
    restored = visible | {edge(parent, target) for parent in parents}
    if not parents or not strict_obstruction(evidence, restored, directed):
        yield f"{target}: hidden lines require a nonplanarity proof or direction obstruction; redraw first"
    for parent in sorted(parents - component(target, visible)):
        yield f"{target}: hiding the line from {parent} disconnects the visible graph"

def known_edges(lines):
    visible = {edge(parent["key"], child["key"]) for parent, child, shown in lines if shown}
    directed = {(parent["key"], child["key"]) for parent, child, _ in lines}
    return visible, directed

def visibility_problems(lines, hidden, proofs):
    """Each hover-only set must be necessary even with all other exceptions already applied."""
    visible, directed = known_edges(lines)
    for target in sorted(set(proofs) - hidden):
        yield f"{target}: stale hidden-line proof"
    for target in sorted(hidden):
        edges = hidden_parents(target, lines), visible, directed
        yield from target_problems(target, edges, proofs.get(target, ()))

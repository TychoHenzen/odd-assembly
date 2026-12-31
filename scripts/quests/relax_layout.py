"""Propose compact quest coordinates without writing source or generated files."""
import argparse
import importlib
import json
from types import SimpleNamespace

from geometry import EPSILON
from layout import chapter_problems, direction_of, same_chapter_lines
from relax_geometry import metrics, roomy, shared_rays as shared_rays

def cost(quests, edges):
    width, height, longest, total = metrics(quests, edges)
    jog = sum(min(abs(a["x"] - b["x"]), abs(a["y"] - b["y"])) for a, b, _ in edges)
    return 3 * (width + height) + 2 * longest + total + jog / 2

def trailing(quests, axis, cut):
    return [q for q in quests if q[axis] >= cut]

def axis_moves(quests, axis, step):
    cuts = sorted({q[axis] for q in quests})[1:]
    yield from ((axis, trailing(quests, axis, cut), -step) for cut in cuts)
    for quest in quests:
        yield axis, [quest], -step
        yield axis, [quest], step

def moves(quests, step):
    for axis in ("x", "y"):
        yield from axis_moves(quests, axis, step)

def admissible(layout):
    if not roomy(layout.module.QUESTS, layout.edges, layout.forward):
        return False
    return not next(chapter_problems(layout.key, layout.module), None) and not next(shared_rays(layout.edges), None)

def set_axis(group, axis, values):
    for q, value in zip(group, values, strict=True):
        q[axis] = value

def score_move(layout, move, best):
    axis, group, shift = move
    old = [q[axis] for q in group]
    set_axis(group, axis, (value + shift for value in old))
    score = cost(layout.module.QUESTS, layout.edges)
    if score < best - EPSILON and admissible(layout):
        return score
    set_axis(group, axis, old)
    return best

def improve(layout, step):
    quests, edges = layout.module.QUESTS, layout.edges
    initial = best = cost(quests, edges)
    for move in moves(quests, step):
        best = score_move(layout, move, best)
    return best < initial - EPSILON

def verify_embedding(layout):
    problems = [*chapter_problems(layout.key, layout.module), *shared_rays(layout.edges)]
    if problems:
        raise ValueError("start from a valid embedding: " + "; ".join(problems))

def start(key, source):
    quests = [dict(q) for q in source.QUESTS]
    if not quests or any(q["hide_lines"] for q in quests):
        raise ValueError("start from a nonempty chapter with every prerequisite visible")
    chapter = SimpleNamespace(QUESTS=quests, DIRECTION=direction_of(source))
    forward = {"right": "x", "down": "y"}.get(chapter.DIRECTION)
    layout = SimpleNamespace(key=key, module=chapter, edges=same_chapter_lines(key, chapter), forward=forward)
    verify_embedding(layout)
    return layout

def settle(layout):
    for step in (1, 0.5, 0.25):
        for _ in range(24):
            if not improve(layout, step):
                break

def propose(key, source):
    layout = start(key, source)
    quests, edges = layout.module.QUESTS, layout.edges
    before = metrics(quests, edges)
    settle(layout)
    return {"before": before, "after": metrics(quests, edges),
            "positions": {q["key"]: [q["x"], q["y"]] for q in quests}}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter", help="chapter module, for example blood")
    args = parser.parse_args()
    source = importlib.import_module(f"chapters.{args.chapter}")
    try:
        result = propose(args.chapter, source)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps({"units": ["width", "height", "longest_edge", "total_edges"], **result}, indent=2))


if __name__ == "__main__":
    main()

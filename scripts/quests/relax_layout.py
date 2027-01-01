"""Propose compact quest coordinates without writing source or generated files."""
import argparse
import importlib
import json

from geometry import EPSILON
from layout import chapter_problems, drawing_problems
from relax_setup import start as start, verify_embedding as verify_embedding
from relax_geometry import angle_penalty as angle_penalty, cost as cost, metrics, shared_rays as shared_rays
from relax_report import report_metrics
from relax_octilinear import snap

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
    if layout.soft_axis:
        return not next(drawing_problems(layout.key, layout.module, layout.edges), None)
    return not next(chapter_problems(layout.key, layout.module), None) and not next(shared_rays(layout.edges), None)

def set_axis(group, axis, values):
    for q, value in zip(group, values, strict=True):
        q[axis] = value

def score_move(layout, move, best):
    axis, group, shift = move
    old = [q[axis] for q in group]
    set_axis(group, axis, (value + shift for value in old))
    score = cost(layout.module.QUESTS, layout.edges, layout.soft_axis)
    if score < best - EPSILON and admissible(layout):
        return score
    set_axis(group, axis, old)
    return best

def improve(layout, step):
    quests, edges = layout.module.QUESTS, layout.edges
    initial = best = cost(quests, edges, layout.soft_axis)
    for move in moves(quests, step):
        best = score_move(layout, move, best)
    return best < initial - EPSILON

def settle(layout):
    if layout.soft_axis:
        snap(layout, admissible)
        return
    for step in (1, 0.5, 0.25):
        for _ in range(24):
            if not improve(layout, step):
                break

def propose(key, source):
    layout = start(key, source)
    quests, edges = layout.module.QUESTS, layout.edges
    before = metrics(quests, edges)
    before_report = report_metrics(quests, edges)
    before_positions = {quest["key"]: [quest["x"], quest["y"]] for quest in quests}
    settle(layout)
    return {"before": before, "after": metrics(quests, edges),
            "measurements": {"before": before_report, "after": report_metrics(quests, edges)},
            "drawing_valid": admissible(layout),
            "before_positions": before_positions,
            "positions": {q["key"]: [q["x"], q["y"]] for q in quests}}

def apply_compact_layouts(modules):
    for key, module in modules.items():
        if not getattr(module, "COMPACT_LAYOUT", False):
            continue
        positions = propose(key, module)["positions"]
        for quest in module.QUESTS:
            quest["x"], quest["y"] = positions[quest["key"]]

def cross_chapter_dependencies(key, source):
    counts = {}
    for quest in source.QUESTS:
        for dependency in quest["after"]:
            chapter, separator, _ = dependency.partition("/")
            if separator and chapter != key:
                counts[chapter] = counts.get(chapter, 0) + 1
    return counts

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter", help="chapter module, for example blood")
    args = parser.parse_args()
    source = importlib.import_module(f"chapters.{args.chapter}")
    try:
        result = propose(args.chapter, source)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps({
        "units": ["width", "height", "longest_edge", "total_edge_length"],
        "cross_chapter_dependencies": cross_chapter_dependencies(args.chapter, source),
        **result,
    }, indent=2))


if __name__ == "__main__":
    main()

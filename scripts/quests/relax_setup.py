"""Prepare a validated layout and preserve strict behavior unless opted in."""
from types import SimpleNamespace

from layout import chapter_problems, direction_of, same_chapter_lines, soft_direction
from relax_geometry import shared_rays


def verify_embedding(layout):
    problems = [*chapter_problems(layout.key, layout.module), *shared_rays(layout.edges)]
    if problems:
        raise ValueError("start from a valid embedding: " + "; ".join(problems))


def require_start(quests, soft):
    if not quests or (not soft and any(q["hide_lines"] for q in quests)):
        raise ValueError("start from a nonempty chapter with every prerequisite visible")


def axes(chapter):
    forward = {"right": "x", "down": "y"}.get(chapter.DIRECTION)
    if soft_direction(chapter):
        return None, forward
    return forward, None


def start(key, source):
    quests = [dict(q) for q in source.QUESTS]
    soft = soft_direction(source)
    require_start(quests, soft)
    chapter = SimpleNamespace(QUESTS=quests, DIRECTION=direction_of(source), SOFT_DIRECTION=soft)
    forward, soft_axis = axes(chapter)
    edges = [line for line in same_chapter_lines(key, chapter) if line[2]]
    layout = SimpleNamespace(key=key, module=chapter, edges=edges, forward=forward, soft_axis=soft_axis)
    verify_embedding(layout)
    return layout

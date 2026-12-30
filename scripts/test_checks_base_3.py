# ruff: noqa: F401
from test_checks_base_1 import layout


def needed(quests, where, found=None):
    """Returns (chapter, key) of every quest that `where` needs, directly or not."""
    if found is None:
        found = {}
    if where in found:
        return found[where]
    direct = {layout.chapter_and_name(where[0], name) for name in quests[where]["after"]}
    result = set(direct)
    for before in direct:
        result.update(needed(quests, before, found))
    found[where] = result
    return result

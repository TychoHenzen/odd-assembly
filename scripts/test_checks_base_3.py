# ruff: noqa: F401
from test_checks_base_1 import layout


def needed(quests, where):
    """Returns (chapter, key) of every quest that `where` needs, directly or not."""
    direct = {layout.chapter_and_name(where[0], name) for name in quests[where]["after"]}
    return direct.union(*(needed(quests, before) for before in direct))

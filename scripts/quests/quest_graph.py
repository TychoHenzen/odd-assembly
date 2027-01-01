"""Resolve chapter-local prerequisite links without changing quest semantics."""

def chapter_and_name(key, entry):
    """Turns an entry of `after`, "name" or "chapter/name", into (chapter, name), as gen_quests.dependency does."""
    return tuple(([key] + entry.split("/", 1))[-2:])


def needed_quests(key, quest, quests):
    """The quests of this chapter that the quest lists in `after`. `quests` maps (chapter, key) to a quest."""
    wanted = (chapter_and_name(key, entry) for entry in quest["after"])
    return [quests[name] for name in wanted if name in quests]


def same_chapter_lines(key, module):
    """Returns [(needed, quest, shown)] with one entry per line of the chapter."""
    quests = {(key, quest["key"]): quest for quest in module.QUESTS}
    return [(needed, quest, not quest["hide_lines"])
            for quest in module.QUESTS for needed in needed_quests(key, quest, quests)]

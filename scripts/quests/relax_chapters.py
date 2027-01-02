"""Quest reports grouped by chapter."""


def cross_chapter_dependencies(key, source):
    counts = {}
    for quest in source.QUESTS:
        for dependency in quest["after"]:
            chapter, separator, _ = dependency.partition("/")
            if separator and chapter != key:
                counts[chapter] = counts.get(chapter, 0) + 1
    return counts

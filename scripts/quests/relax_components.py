"""Connected quest groups for layout reports."""


def root(parents, key):
    while parents[key] != key:
        parents[key] = parents[parents[key]]
        key = parents[key]
    return key


def components(quests, edges):
    parents = {quest["key"]: quest["key"] for quest in quests}
    for first, second, _ in edges:
        parents[root(parents, first["key"])] = root(parents, second["key"])

    groups = {}
    for key in parents:
        groups.setdefault(root(parents, key), []).append(key)
    return sorted((sorted(group) for group in groups.values()), key=lambda group: (-len(group), group))

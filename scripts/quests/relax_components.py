"""Connected quest groups for layout reports."""


def components(quests, edges):
    parents = {quest["key"]: quest["key"] for quest in quests}

    def find(key):
        while parents[key] != key:
            parents[key] = parents[parents[key]]
            key = parents[key]
        return key

    for first, second, _ in edges:
        parents[find(first["key"])] = find(second["key"])

    groups = {}
    for key in parents:
        groups.setdefault(find(key), []).append(key)
    return sorted((sorted(group) for group in groups.values()), key=lambda group: (-len(group), group))

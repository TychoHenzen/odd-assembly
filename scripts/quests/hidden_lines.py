"""Find hidden prerequisite lines that have no crossing to avoid."""


def select_edges(lines, visible):
    return [edge[:2] for edge in lines if edge[2] == visible]


def uncovered_quests(lines, cross):
    shown = select_edges(lines, True)
    hidden = select_edges(lines, False)
    return {quest["key"] for _, quest in hidden} - covered_quests(hidden, shown, cross)


def covered_quests(hidden, shown, cross):
    return {quest["key"] for needed, quest in hidden if intersects((needed, quest), shown, cross)}


def intersects(edge, shown, cross):
    return any(cross(edge, line) for line in shown)

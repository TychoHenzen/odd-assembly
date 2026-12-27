from quest_data import challenge, check, gate, item, quest, reward  # noqa: F401

TITLE = "Miniaturization"
ICON = "compactcrafting:field_projector"
GROUP = "odd"

from . import miniature_part1, miniature_part2  # noqa: F401

QUESTS = [
    *miniature_part1.QUESTS,
    *miniature_part2.QUESTS,
]

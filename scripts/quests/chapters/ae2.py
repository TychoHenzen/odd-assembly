from quest_data import check, gate, item, quest  # noqa: F401

TITLE = "6. ME Network"
ICON = "ae2:controller"
GROUP = "milestone1"

from . import ae2_part1, ae2_part2  # noqa: F401

QUESTS = [
    *ae2_part1.QUESTS,
    *ae2_part2.QUESTS,
]

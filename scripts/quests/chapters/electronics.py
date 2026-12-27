from quest_data import challenge, check, gate, item, quest, reward, route  # noqa: F401

TITLE = "Crystals, Light and Chips"
ICON = "odd:developed_wafer"
GROUP = "odd"
DIRECTION = "down"  # this chapter reads from top to bottom, and the others from left to right

from . import electronics_part1, electronics_part2  # noqa: F401

QUESTS = [
    *electronics_part1.QUESTS,
    *electronics_part2.QUESTS,
]

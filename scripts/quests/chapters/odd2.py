from quest_data import challenge, check, gate, item, quest, reward, route  # noqa: F401

TITLE = "Crafting in the World"
ICON = "minecraft:campfire"
GROUP = "odd"

from . import odd2_part1, odd2_part2, odd2_part3, odd2_part4, odd2_part5, odd2_part6, odd2_part7  # noqa: F401

QUESTS = [
    *odd2_part1.QUESTS,
    *odd2_part2.QUESTS,
    *odd2_part3.QUESTS,
    *odd2_part4.QUESTS,
    *odd2_part5.QUESTS,
    *odd2_part6.QUESTS,
    *odd2_part7.QUESTS,
]

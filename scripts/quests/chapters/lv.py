from quest_data import challenge, check, gate, item, quest, reward  # noqa: F401

TITLE = "4. Low Voltage"
ICON = "gtceu:lv_machine_hull"
GROUP = "milestone1"

from . import lv_part1, lv_part2  # noqa: F401

QUESTS = [
    *lv_part1.QUESTS,
    *lv_part2.QUESTS,
]

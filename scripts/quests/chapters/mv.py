from quest_data import challenge, check, fluid, gate, item, quest, reward  # noqa: F401

TITLE = "5. Medium Voltage"
ICON = "gtceu:mv_machine_hull"
GROUP = "milestone1"

from . import mv_part1, mv_part2, mv_part3  # noqa: F401

QUESTS = [
    *mv_part1.QUESTS,
    *mv_part2.QUESTS,
    *mv_part3.QUESTS,
]

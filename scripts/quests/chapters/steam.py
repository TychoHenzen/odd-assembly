from quest_data import check, gate, item, quest, reward  # noqa: F401

TITLE = "3. Steam Age"
ICON = "gtceu:lp_steam_solid_boiler"
GROUP = "milestone1"

from . import steam_part1, steam_part2  # noqa: F401

QUESTS = [
    *steam_part1.QUESTS,
    *steam_part2.QUESTS,
]

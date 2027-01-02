"""LP and ritual requirements for Blood Magic dungeon exploration."""

SIMPLE_DUNGEON_LP = 80_000
MAGICIAN_ORB_CAPACITY = 150_000
SIMPLE_DUNGEON_LP_FACT = f"@bloodmagic:lp:{SIMPLE_DUNGEON_LP}"

DUNGEON_ACTIONS = [
    # Native Edge of the Hidden Realm: 36 ritual stones, weak crystal, and 80,000 LP.
    # The tier-3 magician orb holds 150,000 LP; this fact models filling it to the cost.
    # ASSUMPTION: explore enough rooms (keys and Tau are randomized loot).
    ("exploring the Blood Magic simple dungeon",
     ["!bloodmagic:masterritualstone", "!36 bloodmagic:ritualstone", "!bloodmagic:ritualdiviner",
      "!bloodmagic:activationcrystalweak", "!bloodmagic:magicianbloodorb", f"!{SIMPLE_DUNGEON_LP_FACT}",
      "!@altar:2"],
     ["bloodmagic:weak_tau", "bloodmagic:strong_tau"]),
    (f"filling a magician blood orb with {SIMPLE_DUNGEON_LP:,} LP",
     ["!bloodmagic:magicianbloodorb", "!bloodmagic:sacrificialdagger", "!@altar:2"],
     [SIMPLE_DUNGEON_LP_FACT]),
]

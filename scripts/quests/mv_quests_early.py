from mv_create_gates import CREATE_GATES
from quest_data import fluid, gate, item, quest

EARLY_QUESTS = [
    quest("aluminium", "Aluminium", 2.375, 14.765625, item("gtceu:aluminium_ingot", 16),
          after=["lv/ebf", "lv/bender", "steam/create_mixer", "thermal_centrifuge"], shape="gear",
          text="The thermal centrifuge supplies sodalite for aluminium. Smelt the dust in the electric blast furnace "
               "and feed the ingots into an LV bender for plates. One MV hull takes about nine ingots, and one field "
               "of machine cores takes four hulls."),
    gate("glass_wool", "Glass Wool", 11.953125, 7.46875, item("odd:glass_wool", 16),
         after=["island/hammer", "steam/steel", "steam/compressor", "steam/alloy"],
         text=["Every printed phenolic board takes two tufts of glass wool for its fibre, and only a hammer "
               "makes them. Smelt sand into glass, put a block of glass on the ground and break it with a "
               "hammer. One block gives four tufts. A crook, a pickaxe and a macerator give none, so a wooden "
               "hammer from your first day is enough.",
               "To automate it, stand a Create deployer that holds a hammer in front of a glass block and set it to "
               "punch, then let a mechanical arm or a funnel put a new block there after each break. Feed the glass "
               "from a chest, and collect the wool with a funnel below. A line of eight deployers keeps up with an "
               "MV factory."]),
    gate("resin", "Molten Resin", 6.546875, 11.234375, fluid("odd:molten_resin", 1000),
         after=["island/crucible", "steam/rubber"],
         text=["The bare phenolic board is bonded with resin, and only a fired crucible melts sticky resin into a "
               "fluid. Put the crucible over a heat source, such as a torch or a lit furnace, drop sticky resin in "
               "it and take the fluid out with a bucket. One resin fills a quarter of a bucket.",
               "To automate it, run a hopper from the resin line into a fired crucible above a lava block or a "
               "furnace, and a pipe from the crucible to the assembler. The latex line from Steam Age already gives "
               "you the resin, so one crucible for each two assemblers is enough."]),
    gate("smoke", "Smoked Sawdust", 4.671875, 12.46875, item("odd:smoked_sawdust", 16), after=["aluminium"],
         text=["The phenolic board of every good circuit takes sawdust that a smoker has cured: two for every pair "
               "of boards. Put wood dust and fuel into a smoker. It is quick, five seconds for each dust. Plain wood "
               "dust no longer goes into the board.",
               "To automate it, put a hopper on top of a smoker and a chest of wood dust on that hopper. Put a "
               "second hopper below the smoker, with a chest below that for the smoked dust, and feed fuel from a "
               "hopper at the side. It needs no player near it. A row of smokers beside one belt of hoppers keeps up "
               "with a circuit line."]),
    gate("temper", "Tempered Rod", 2.375, 27.0, item("odd:tempered_rod", 16), after=["aluminium"],
         text=["Every MV motor takes one aluminium rod that a blast furnace tempered. A blast furnace is a furnace "
               "with five iron ingots and three smooth stone around it. Put an aluminium rod and fuel into it and "
               "take out the tempered rod after five seconds. A plain furnace does not do it, and neither does the "
               "electric blast furnace of GregTech.",
               "To automate it, put a hopper on top of the blast furnace with a chest of aluminium rods on it, a "
               "second hopper below with a chest for the tempered rods, and fuel from a hopper at the side. Motors "
               "go into pistons, pumps, conveyors and robot arms, so this line runs all the time."]),
    gate("plunger", "Forged Plunger", 11.953125, 21.0625, item("odd:forged_plunger", 16), after=["aluminium"],
         text=["Every MV electric piston takes a plunger from a smithing table. Put a steel bolt in the left slot, "
               "an aluminium rod in the middle and an aluminium plate on the right. A smithing table is two iron "
               "ingots and four planks. A plain crafting table cannot do it.",
               "A smithing table has no inventory, so no hopper and no turtle can use it. To automate it, use an AE2 "
               "pattern. That is the intended route, and it is tested on a server. Encode a smithing pattern in "
               "the pattern encoding terminal, put it into a pattern provider that touches a molecular "
               "assembler, and ask the network for plungers. The assembler forges them from the bolts, rods "
               "and plates in the network with no player near it."], hide_lines=True),
    *CREATE_GATES,
]

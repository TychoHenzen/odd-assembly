from quest_data import challenge, check, fluid, gate, item, quest, reward  # noqa: F401

QUESTS = [
    quest("aluminium", "Aluminium", -2, 5.5, item("gtceu:aluminium_ingot", 16),
          after=["lv/ebf", "lv/bender"], shape="gear",
          text="The electric blast furnace smelts aluminium dust into ingots. Feed those to an LV bender for plates. "
               "One MV hull takes about nine ingots, and one field of machine cores takes four hulls."),
    gate("glass_wool", "Glass Wool", 1.25, 2.25, item("odd:glass_wool", 16),
         after=["island/hammer", "steam/steel", "steam/compressor", "steam/alloy"],
         text=["Every printed phenolic board takes two tufts of glass wool for its fibre, and only a hammer "
               "makes them. Smelt sand into glass, put a block of glass on the ground and break it with a "
               "hammer. One block gives four tufts. A crook, a pickaxe and a macerator give none, so a wooden "
               "hammer from your first day is enough.",
               "To automate it, stand a Create deployer that holds a hammer in front of a glass block and set it to "
               "punch, then let a mechanical arm or a funnel put a new block there after each break. Feed the glass "
               "from a chest, and collect the wool with a funnel below. A line of eight deployers keeps up with an "
               "MV factory."]),
    gate("resin", "Molten Resin", 2.75, 1.25, fluid("odd:molten_resin", 1000),
         after=["island/crucible", "steam/rubber"],
         text=["The bare phenolic board is bonded with resin, and only a fired crucible melts sticky resin into a "
               "fluid. Put the crucible over a heat source, such as a torch or a lit furnace, drop sticky resin in "
               "it and take the fluid out with a bucket. One resin fills a quarter of a bucket.",
               "To automate it, run a hopper from the resin line into a fired crucible above a lava block or a "
               "furnace, and a pipe from the crucible to the assembler. The latex line from Steam Age already gives "
               "you the resin, so one crucible for each two assemblers is enough."]),
    gate("smoke", "Smoked Sawdust", 1.75, 4.75, item("odd:smoked_sawdust", 16), after=["aluminium"],
         text=["The phenolic board of every good circuit takes sawdust that a smoker has cured: two for every pair "
               "of boards. Put wood dust and fuel into a smoker. It is quick, five seconds for each dust. Plain wood "
               "dust no longer goes into the board.",
               "To automate it, put a hopper on top of a smoker and a chest of wood dust on that hopper. Put a "
               "second hopper below the smoker, with a chest below that for the smoked dust, and feed fuel from a "
               "hopper at the side. It needs no player near it. A row of smokers beside one belt of hoppers keeps up "
               "with a circuit line."]),
    gate("temper", "Tempered Rod", 0.25, 8.5, item("odd:tempered_rod", 16), after=["aluminium"],
         text=["Every MV motor takes one aluminium rod that a blast furnace tempered. A blast furnace is a furnace "
               "with five iron ingots and three smooth stone around it. Put an aluminium rod and fuel into it and "
               "take out the tempered rod after five seconds. A plain furnace does not do it, and neither does the "
               "electric blast furnace of GregTech.",
               "To automate it, put a hopper on top of the blast furnace with a chest of aluminium rods on it, a "
               "second hopper below with a chest for the tempered rods, and fuel from a hopper at the side. Motors "
               "go into pistons, pumps, conveyors and robot arms, so this line runs all the time."]),
    gate("plunger", "Forged Plunger", -0.25, 3, item("odd:forged_plunger", 16), after=["aluminium"],
         text=["Every MV electric piston takes a plunger from a smithing table. Put a steel bolt in the left slot, "
               "an aluminium rod in the middle and an aluminium plate on the right. A smithing table is two iron "
               "ingots and four planks. A plain crafting table cannot do it.",
               "A smithing table has no inventory, so no hopper and no turtle can use it. To automate it, use an AE2 "
               "pattern. That is the intended route, and it is tested on a server. Encode a smithing pattern in "
               "the pattern encoding terminal, put it into a pattern provider that touches a molecular "
               "assembler, and ask the network for plungers. The assembler forges them from the bolts, rods "
               "and plates in the network with no player near it."]),
    quest("good_circuit", "Good Circuit", 4, 4.75, item("gtceu:good_electronic_circuit", 2),
          after=["blood/slate", "lv/assembler", "electronics/diodes", "lv/chem", "glass_wool", "resin",
                 "smoke"],
          hide_lines=True,
          text=["Its phenolic circuit board starts in an assembler, which presses a blank slate from the blood altar, "
                "smoked sawdust, glue and a little molten resin into two bare boards. One slate makes two boards. The "
                "etching then takes two tufts of glass wool.",
                "Its diodes take doped junctions from a mana pool, or a silicon wafer. Two magics, a glue pot and an "
                "assembler for one circuit."]),
    gate("carbon_sheet", "Carbon Sheet", 1, 10, item("odd:carbon_sheet", 8), after=["odd2/ore_anvil"],
         text=["Every craft of MV casings takes four carbon sheets, and only a falling anvil makes one. Lift "
               "an anvil above a block of coal and drop it. The block flattens into eight sheets. Craft the coal "
               "block from nine coal, and break the anvil's fall with nothing but the block.",
               "To automate it, put a coal block on the floor of a shaft and let a piston or a deployer place an anvil "
               "at the top, and a turtle or a mechanical arm lifts it back. The sheets come to rest around the "
               "block, so a funnel on each side collects them."]),
    gate("mv_casing", "MV Machine Casing", 2, 7,
          [item("gtceu:mv_machine_casing", 3), item("gtceu:lv_extruder")],
          after=["aluminium", "steam/lv_casing", "carbon_sheet"], hide_lines=True,
          text=["Each batch of MV casings takes four long steel rods. An LV extruder makes them from steel ingots. "
                "Ordinary steel rods still have their early crafting routes.",
                "To automate the rods, keep a rod extruder mold in the extruder, feed steel ingots from a chest with "
                "a hopper or conveyor, and route the rods from its output into a chest with a filtered pipe. "
                "Keep it powered.",
                "The MV casing line keeps the spout and washing fan from the LV line, then uses a wall of six by six "
                "mechanical crafters. One craft takes 24 aluminium plates, four carbon sheets, "
                "four long steel rods and four brass casings, and gives three casings.",
                "Feed aluminium plates by belt under the spout with 100 mB of lava, then through the fan blowing "
                "across water. Route each quenched plate back to the crafter array's top-left recipe cell.",
                "The wall needs 72 stress units for each RPM. Eleven more crafters turn your LV wall into this one, but "
                "a second wall lets you make both casings at once.",
                "Feed the other cells from behind as you did with the LV wall. All 36 cells are in use, so it needs "
                "no slot covers."]),
]

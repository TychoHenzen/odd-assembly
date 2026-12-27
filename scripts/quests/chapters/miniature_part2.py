from quest_data import challenge, check, gate, item, quest, reward  # noqa: F401

QUESTS = [
    quest("thermal_core", "Thermal Core", 6, 8, item("odd:thermal_core", 4), after=["cores", "odd2/clad", "coil_field"],
          text=["For furnaces, alloy smelters, arc furnaces, extruders, turbines and the pyrolyse oven.",
                "It takes ten blocks of clad steel, eight of firebricks and four cupronickel coils, and blaze powder is the catalyst. A blast, a kiln "
                "and another field all work for this one, so make it the last of the four that you automate."]),
    quest("reaction_core", "Reaction Core", 10, 3, item("odd:reaction_core", 4),
          after=["cores", "botania/mana_pool", "blood/slate", "botania/endoflame", "botania/wand"],
          text=["For chemical reactors, electrolyzers, centrifuges, mixers, autoclaves and pumps.",
                "Ten fluid tanks and eight mana glass hold the liquid, solid steel casings hold the pressure, and a blank slate wakes "
                "the core up. Glass becomes mana glass in a mana pool."]),
    quest("logic_core", "Logic Core", 8, 6.75, item("odd:logic_core", 4), after=["cores", "ae2/charged"],
          text=["For assemblers, circuit assemblers, laser engravers, scanners and polarizers.",
                "It is made of quartz glass, ten redstone blocks and four computers, and a charged certus crystal is the catalyst. "
                "The computers are the ones that you know from the turtles.",
                "The next thunderstorm decides when you get your first MV assembler. Collect crystals early."]),
    gate("core_stock", "Sixteen Machines", 12, 7.5,
         [item("odd:forge_core", 4), item("odd:thermal_core", 4), item("odd:reaction_core", 4), item("odd:logic_core", 4)],
         after=["forge_core", "thermal_core", "reaction_core", "logic_core"],
         text=["Keep four of each kind in stock and a new machine is only ever a crafting table away.",
               "A level emitter on a drawer or a requester can tell the turtles when to start. A redstone signal is all a "
               "startup file has to look at."],
         choice=[reward("gtceu:good_electronic_circuit", 4), reward("odd:wiring_harness", 2), reward("odd:clad_steel", 16)]),
    quest("kanthal", "Kanthal", 6, 11.25, [item("gtceu:hot_kanthal_ingot"), item("gtceu:kanthal_ingot", 8)],
          after=["mv/ebf_mv"],
          text=["Kanthal is iron, aluminium and chromium. The electric blast furnace needs two MV energy hatches for it.",
                "The ingots come out hot, and a chemical bath is the slow way to cool them. Throw them into a pool of water "
                "instead. Each takes eight seconds, and the steam takes the pool with it after about eight ingots.",
                "The sieve gives chromium only inside rubies, which you split in an electrolyzer. An orechid grows chromite, "
                "which holds much more of it."]),
    quest("kanthal_coils", "Kanthal Coils", 8, 11.25, [item("odd:kanthal_winding", 12), item("gtceu:kanthal_coil_block", 16)],
          after=["kanthal"], optional=True, size=1.25,
          text="The layout is the one of the cupronickel coil, with kanthal windings and a copper ingot as the catalyst. The "
               "blast furnace becomes hotter and wastes less energy on everything it could do before."),
]

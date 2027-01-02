from quest_data import check, gate, item, quest, reward

QUESTS = [
    # The four cores
    gate("cores", "Machine Cores", 4.375, 4.65625, check(),
          after=["first_craft", "mv/mv_hull", "odd2/harness"], icon="odd:forge_core",
         subtitle="Not every machine is alike",
         text=["An MV machine is not built from a hull. It is built from a core, and a core is four hulls shrunk around a "
               "wiring harness, together with whatever that kind of machine lives on.",
               "There are four kinds. Forge cores hit and cut, thermal cores burn, reaction cores stir and pump, "
               "and logic "
               "cores decide. One field gives four of a kind, so a new field always means four new machines.",
               "Hatches, buses, transformers and the ME controller still take a plain hull."]),
    quest("forge_core", "Forge Core", 6.84375, 5.90625, item("odd:forge_core", 4),
          after=["cores", "odd2/clad",
                 "machine_gates/packer", "machine_gates/canner", "machine_gates/fluid_heater"],
          text=["For benders, lathes, cutters, wiremills, macerators, compressors, forming presses and their like.",
                "The floor and lid take ten packed core lids and eight canned core corners. Between them "
                "stand four gearboxes, the hulls and the harness. The catalyst is an LV piston.",
                "The blast site sets the pace here, because each field uses up a whole blast."]),
    quest("thermal_core", "Thermal Core", 5.90625, 3.125, item("odd:thermal_core", 4),
          after=["cores", "odd2/clad", "coil_field",
                 "machine_gates/packer", "machine_gates/canner", "machine_gates/fluid_heater"],
          text=["For furnaces, alloy smelters, arc furnaces, extruders, turbines and the pyrolyse oven.",
                "It takes ten packed core lids, eight canned core corners and four cupronickel coils, "
                "and blaze powder is the catalyst. A blast, a kiln and another field all work for this one, "
                "so make it the last of the four that you automate."]),
    quest("reaction_core", "Reaction Core", 6.21875, 4.65625, item("odd:reaction_core", 4),
          after=["cores", "botania/mana_pool", "blood/slate", "botania/endoflame", "botania/wand",
                 "machine_gates/packer", "machine_gates/canner", "machine_gates/fluid_heater"],
          text=["For chemical reactors, electrolyzers, centrifuges, mixers, autoclaves and pumps.",
                "Ten packed core lids and eight canned core corners form the shell. Four solid steel casings hold "
                "the pressure, and a blank slate wakes the core up."]),
    quest("logic_core", "Logic Core", 7.15625, 7.4375, item("odd:logic_core", 4),
          after=["cores", "ae2/charged",
                 "machine_gates/packer", "machine_gates/canner", "machine_gates/fluid_heater"],
          text=["For assemblers, circuit assemblers, laser engravers, scanners and polarizers.",
                "The shell takes ten packed core lids and eight canned core corners. The middle layer needs four computers; "
                "a charged certus crystal is the catalyst. Use the same computers you use to make turtles.",
                "The next thunderstorm decides when you get your first MV assembler. Collect crystals early."]),
    gate("core_stock", "Sixteen Machines", 8.6875, 5.90625,
         [item("odd:forge_core", 4), item("odd:thermal_core", 4), item("odd:reaction_core", 4), item("odd:logic_core", 4)],
         after=["forge_core", "thermal_core", "reaction_core", "logic_core"],
         text=["Keep four of each kind in stock and a new machine is only ever a crafting table away.",
               "A level emitter on a drawer or a requester can tell the turtles when to start. A redstone signal is all a "
               "startup file has to look at."],
         choice=[reward("gtceu:good_electronic_circuit", 4), reward("odd:wiring_harness", 2), reward("odd:clad_steel", 16)]),
]

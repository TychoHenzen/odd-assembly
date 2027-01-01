from quest_data import challenge, check, gate, item, quest, reward

MACHINE_QUESTS = [
    gate("mv_assembler", "MV Assembler", 11.953125, 17.875, item("gtceu:mv_assembler"),
         after=["mv_hull", "good_circuit", "mv_motor", "odd2/create", "miniature/logic_core", "plunger",
                 "etched_rod", "machine_gates/packer", "machine_gates/fluid_heater", "machine_gates/canner"],
         text=["Its robot arms and conveyor modules take MV mechanisms, and its core is a logic core. The arms take "
               "pistons, and a piston takes a forged plunger and an etched rod.",
               "Most of this tier's parts have an assembler recipe that saves material. Check the recipe viewer "
               "before you craft anything by hand from here on."]),
    quest("mv_power", "MV Power", 10.328125, 20.875, item("gtceu:mv_steam_turbine"),
          after=["mv_hull", "good_circuit", "mv_motor", "miniature/thermal_core",
                 "machine_gates/packer", "machine_gates/fluid_heater", "machine_gates/canner"], hide_lines=True,
          text=["MV is 128 EU per tick for each amp. A transformer turns four amps of LV into one of MV, and that is "
                "good enough for the first machines.",
                "Then pick a fuel. Steam is what you know. Natural gas from the void burns in a gas turbine. A "
                "machine that has too little power loses its progress, so watch the first long recipes.",
                "Claim either coin reward to open a 7-by-7 chunk building area."]),
    quest("ebf_mv", "A Stronger Furnace", 10.328125, 19.5, item("gtceu:mv_energy_input_hatch", 2),
          after=["mv_power", "electronics/engraver", "mv_assembler"],
          text="Two MV energy hatches in place of the LV ones let the blast furnace smelt recipes of up to 480 EU "
               "per tick, such as kanthal. Everything else runs faster."),
    quest("mv_circuit_assembler", "MV Circuit Assembler", 15.328125, 11.453125,
          item("gtceu:mv_circuit_assembler"), shape="gear", size=1.25,
          after=["mv_emitter", "integrated", "miniature/kanthal"],
          text=["It needs an MV emitter and two advanced integrated circuits, which belong to the next tier. An LV "
                "circuit assembler makes them from your first chips, so nothing forbids it.",
                "It is also the machine that makes everything after it cheaper. Two good integrated circuits come "
                "from each phenolic board, and so from half a slate."]),
    quest("integrated", "Integrated Circuit", 15.328125, 9.90625,
          [item("gtceu:basic_integrated_circuit", 4), item("gtceu:lv_circuit_assembler")],
          after=["electronics/chips"],
          text=["A chip replaces a handful of tubes, and one chip makes two basic circuits. One wafer cuts into "
                "eight chips, one boule into sixteen wafers, and eight seeds grow one boule.",
                "So 256 circuits hang on four crystals that grew under a dripping stalactite."]),
    challenge("circuit_plant", "The Circuit Plant", 15.328125, 8.53125,
              [check(), item("gtceu:good_integrated_circuit", 16)],
              after=["integrated", "electronics/litho_line"], icon="gtceu:good_integrated_circuit",
              text=["Join the lines: wafers from the light pool, slates from the altar, junctions from the mana pool, "
                    "cable from the latex pool.",
                    "Each has its own rhythm. The altar is slow and steady, the pool is quick and runs dry, the "
                    "crystals come at random. Put a buffer behind each of them that lasts as long as its worst pause.",
                    "Failure: a network that orders all circuits at once drains every buffer, and then the slowest "
                    "line decides. Keep a stock and refill it, instead of ordering when you need them."],
              choice=[reward("ae2:logic_processor", 8), reward("odd:developed_wafer", 8),
                      reward("bloodmagic:blankslate", 16)]),
]

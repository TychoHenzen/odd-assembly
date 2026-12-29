from quest_data import challenge, check, gate, item, quest, reward

QUESTS = [
    gate("mv_hull", "MV Machine Hull", 3.75, 7.75,item("gtceu:mv_machine_hull"),
         after=["mv_casing", "miniature/first_craft", "metamorphic"],
         text=["Every MV hull takes an MV casing, a miniaturized frame, two stone insulators and a block of "
               "metamorphic stone. Build the turtle for the frames before you build many machines, and set a "
               "mechanical chisel to the insulator, because the hulls take dozens of them. In the crafting grid the "
               "stone takes the place of one iron plate.",
               "Hatches, buses and transformers are made from this hull. The machines themselves take a core, and four hulls "
               "go into each field of cores. The chapter Miniaturization goes on from here."]),
    quest("mv_emitter", "MV Emitter", 12, 0.25, item("gtceu:mv_emitter"),
          after=["botania/elemental_runes", "good_circuit"],
          text="An assembler makes the emitter, and an LV assembler is enough. It takes a rune of fire and a rune of "
               "air."),
    quest("mv_sensor", "MV Sensor", 12, 7, item("gtceu:mv_sensor"),
          after=["botania/elemental_runes", "good_circuit", "aluminium"],
          text="The sensor takes a rune of water and a rune of earth. An assembler makes it, and so do your hands.",
          hide_lines=True),
    quest("mv_motor", "MV Motor", 4, 9.5, item("gtceu:mv_electric_motor", 2),
          after=["odd2/magnet_supply", "temper", "bearing"],
          text="Only an assembler makes the motor. It takes a tempered rod from a blast furnace and an oiled bearing "
               "from the alchemy table. The steel rod inside has to be magnetic, and only lightning can do that at "
               "this tier, from the sky or from a Tesla coil. Motors go into everything, so make them in batches of "
               "sixteen."),
    gate("plant_fibre", "Plant Fibre", 4.5, 11.75, item("odd:plant_fibre", 8), after=["island/crook", "island/string_mesh"],
         text=["A pump seals with plant fibre, and only a crook strips it. Break a jungle leaf block with a crook: "
               "one leaf in two gives a fibre. The crook from your first day is enough, and shears do nothing.",
               "To automate it, set a Create deployer that holds a crook to punch the leaves of a jungle tree, and "
               "plant the saplings back with a second deployer. A tree in a loaded chunk gives about as much fibre as "
               "a pump line takes."]),
    quest("mv_pump", "MV Pump", 6, 10, item("gtceu:mv_electric_pump"),
          after=["mv_motor", "blood/heart_valve", "plant_fibre", "gasket", "botania/brewed_vial"],
          text="An MV pump beats with two heart valves from the blood altar. Two bundles of plant fibre and a cut "
               "gasket seal it, and a vial of the brew of speed primes it. Only an assembler makes it. "
               "Chemical reactors, mixers, centrifuges and ore washers take pumps, and so does the drilling rig."),
    gate("mv_assembler", "MV Assembler", 8, 4.75, item("gtceu:mv_assembler"), hide_lines=True,
         after=["mv_hull", "good_circuit", "mv_motor", "odd2/create", "miniature/logic_core", "plunger",
                "etched_rod"],
         text=["Its robot arms and conveyor modules take MV mechanisms, and its core is a logic core. The arms take "
               "pistons, and a piston takes a forged plunger and an etched rod.",
               "Most of this tier's parts have an assembler recipe that saves material. Check the recipe viewer before you "
               "craft anything by hand from here on."]),
    quest("mv_power", "MV Power", 6, 8.5, item("gtceu:mv_steam_turbine"), after=["mv_hull", "good_circuit", "mv_motor", "miniature/thermal_core"],
          text=["MV is 128 EU per tick for each amp. A transformer turns four amps of LV into one of MV, and that is good "
                "enough for the first machines.",
                "Then pick a fuel. Steam is what you know. Natural gas from the void burns in a gas turbine. A machine that "
                "has too little power loses its progress, so watch the first long recipes."]),
    quest("ebf_mv", "A Stronger Furnace", 10, 5.5, item("gtceu:mv_energy_input_hatch", 2),
          after=["mv_power", "electronics/engraver", "mv_assembler"],
          text="Two MV energy hatches in place of the LV ones let the blast furnace smelt recipes of up to 480 EU per tick, "
               "such as kanthal. Everything else runs faster."),
    quest("mv_circuit_assembler", "MV Circuit Assembler", 16, 3.25, item("gtceu:mv_circuit_assembler"), shape="gear", size=1.25,
          after=["mv_emitter", "integrated", "miniature/kanthal"],
          text=["It needs an MV emitter and two advanced integrated circuits, which belong to the next tier. An LV circuit "
                "assembler makes them from your first chips, so nothing forbids it.",
                "It is also the machine that makes everything after it cheaper. Two good integrated circuits come from each "
                "phenolic board, and so from half a slate."]),
    quest("integrated", "Integrated Circuit", 14, 4.75, [item("gtceu:basic_integrated_circuit", 4), item("gtceu:lv_circuit_assembler")],
          after=["electronics/chips"],
          text=["A chip replaces a handful of tubes, and one chip makes two basic circuits. One wafer cuts into eight chips, one "
                "boule into sixteen wafers, and eight seeds grow one boule.",
                "So 256 circuits hang on four crystals that grew under a dripping stalactite."]),
    challenge("circuit_plant", "The Circuit Plant", 18, 4.75, [check(), item("gtceu:good_integrated_circuit", 16)],
              after=["integrated", "electronics/litho_line"], icon="gtceu:good_integrated_circuit",
              text=["Join the lines: wafers from the light pool, slates from the altar, junctions from the mana pool, cable "
                    "from the latex pool.",
                    "Each has its own rhythm. The altar is slow and steady, the pool is quick and runs dry, the crystals come "
                    "at random. Put a buffer behind each of them that lasts as long as its worst pause.",
                    "Failure: a network that orders all circuits at once drains every buffer, and then the slowest line "
                    "decides. Keep a stock and refill it, instead of ordering when you need them."],
              choice=[reward("ae2:logic_processor", 8), reward("odd:developed_wafer", 8), reward("bloodmagic:blankslate", 16)]),
    quest("mv_chem", "MV Chemical Reactor", 10, 7.75, item("gtceu:mv_chemical_reactor"), after=["mv_hull", "good_circuit", "mv_pump", "miniature/reaction_core"], hide_lines=True,
          text="It runs the same recipes as the LV one, faster, and some that need more power. Polyethylene "
               "saves half of the glue in hulls and three quarters of the gallium in junction diodes."),
    quest("polyethylene", "Polyethylene", 6, 2.5, item("gtceu:polyethylene_plate", 8),
          after=["miniature/core_stock", "good_circuit"],
          text=["Ethylene and oxygen in a chemical reactor. Ethylene comes from ethanol, which wood tar and plants give, or "
                "from oil.",
                "The fluid insulates hulls and diodes, and the sheets go into pipes and casings. This is where the "
                "pack changes from smithing to chemistry."]),
    quest("milestone", "Milestone 1 Complete", 16, 7.75, check(), shape="gear", size=2,
          after=["ae2/autocraft", "integrated", "mv_chem", "mv_motor", "mv_sensor", "miniature/automate", "pocket/large_room"],
          text=["Look around. There is a kiln, a cave of crystals, a pool that eats latex, a rod that waits for a storm, an "
                "altar, and a factory inside a box.",
                "This is the end of the first stretch. High Voltage goes on, with stainless steel and a new coin."]),
]

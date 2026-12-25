from quest_data import challenge, check, gate, item, quest, reward

TITLE = "5. Medium Voltage"
ICON = "gtceu:mv_machine_hull"
GROUP = "milestone1"

QUESTS = [
    quest("aluminium", "Aluminium", -2, 5.5, item("gtceu:aluminium_ingot", 16), after=["lv/ebf"], shape="gear",
          text="The electric blast furnace smelts aluminium dust into ingots. MV machines are made of it. One hull takes "
               "about nine, and one field of machine cores takes four hulls, so keep the furnace running day and night."),
    quest("good_circuit", "Good Circuit", 4, 4.75, item("gtceu:good_electronic_circuit", 2),
          after=["blood/slate", "lv/assembler", "electronics/diodes", "lv/chem"],
          text=["Its phenolic circuit board starts in an assembler, which presses a blank slate from the blood altar, "
                "wood pulp and glue into two bare boards. One slate makes two boards.",
                "Its diodes take doped junctions from a mana pool, or a silicon wafer. Two magics, a glue pot and an "
                "assembler for one circuit."]),
    gate("bearing", "Oiled Bearings", 1, 10.5, [item("bloodmagic:alchemytable"), item("odd:oiled_bearing", 8)],
         after=["aluminium", "blood/slate", "blood/weak_orb"],
         text=["Every MV motor takes an oiled bearing, and the pack has no other recipe for the motor. Put two steel rings "
               "and a bottle of plant oil into the alchemy table, with a weak blood orb in its slot, and four bearings "
               "come out for 500 life essence. The table makes the plant oil too, from two wheat and bone meal. "
               "Motors go into everything, so a factory needs hundreds of bearings.",
               "Automate it with hoppers or pipes. One feeds the rings and the oil into the six input slots, and one takes "
               "the bearings from the output. A pipe with a filter for each ingredient keeps the slots from filling with "
               "the wrong thing. The orb draws life essence from your soul network, so keep the network full."]),
    gate("etched_rod", "Etched Rods", 7, 12.5, [item("bloodmagic:arcaneashes"), item("odd:etched_rod", 8)],
         after=["gasket"],
         text=["Every MV piston takes one etched rod in place of one of its two aluminium rods. Make arcane ashes on the "
               "alchemy table, draw a circle with them on the ground, and throw an aluminium rod and a slate vial into it. "
               "The circle changes both into an etched rod and uses up part of the ashes. A blank slate and five glass "
               "make eight slate vials on the table.",
               "A circle works once, so something has to draw it again for every rod. A turtle can do that: it places the "
               "ashes on the floor below it and then drops the rod and the vial down onto the circle. A second turtle or a "
               "hopper collects the rod. Keep a stock of ashes, because every craft wears them down."]),
    gate("gasket", "Cut Gaskets", 3.5, 12.25, [item("bloodmagic:alchemicalreactionchamber"), item("odd:cut_gasket", 4)],
         after=["bearing", "blood/ritual_stones"],
         text=["Every MV pump takes a cut gasket, besides its two heart valves. Put a rubber plate into the Alchemical "
               "Reaction Chamber and a cutting fluid into its tool slot, and the plate becomes a gasket. The fluid wears "
               "down with every cut. The table makes basic cutting fluid from plant oil, redstone, gunpowder, sugar, coal "
               "dust and a bottle of water, and the chamber itself takes a magician's blood orb and infused slates.",
               "Hoppers and pipes fill and empty the chamber. Feed the plates from a chest and take the gaskets from the "
               "output. The tool wears out, so put a stack of cutting fluids in a chest and let a hopper top up the tool "
               "slot when one is gone."]),
    gate("brewed_vial", "Brewed Speed", 1.5, 0.75, [item("botania:brewery"), check()],
         after=["botania/elemental_runes"],
         text=["Every MV conveyor module takes a vial of the brew of speed, and the pack has no other recipe for it. Make "
               "vials of mana glass, point a mana spreader at the brewery, and put one vial, a nether wart, sugar and "
               "redstone dust into it. When the mana is there, the vial holds the brew. Tick this quest when one does.",
               "A hopper cannot fill the brewery, but a turtle can click the items into it one at a time, as it does with "
               "the runic altar. Give it a chest of vials, wart, sugar and redstone, a chest for the full vials, and a "
               "full mana pool behind the spreader. Every craft takes thousands of mana, so build the flowers first."]),
    gate("metamorphic", "Metamorphic Stone", 2.5, 4.75, [item("botania:marimorphosis"), check()],
         after=["botania/elemental_runes", "botania/apothecary"],
         text=["Every MV hull takes a block of metamorphic stone. A marimorphosis turns the stone around it into "
               "metamorphic stone, one block at a time, when a pool near it has the mana. The biome decides which of the "
               "eight kinds you get, and a hull takes any of them. Tick this quest when the first block lies in the flower's "
               "range.",
               "Stone has to come to the flower and the new blocks have to leave. A cobblestone generator with a furnace "
               "makes the stone. A turtle sets it around the flower, checks each block with inspect, which tells plain stone "
               "from metamorphic, and digs the ones that changed. Only one in eight stones becomes the kind that the "
               "biome favours, so give the flower many blocks at once."]),
    quest("mv_casing", "MV Machine Casing", 2, 7, item("gtceu:mv_machine_casing", 3),
          after=["aluminium", "steam/lv_casing"],
          text=["MV casings need a wall of six by six mechanical crafters. One craft takes 24 aluminium plates, eight "
                "steel rods and four brass casings, and gives three casings.",
                "The wall needs 72 stress units for each RPM. Eleven more crafters turn your LV wall into this one, but "
                "a second wall lets you make both casings at once.",
                "Feed it from behind as you did with the LV wall. All 36 cells are in use, so it needs no slot "
                "covers."]),
    gate("mv_hull", "MV Machine Hull", 3.75, 7.75,item("gtceu:mv_machine_hull"),
         after=["mv_casing", "miniature/first_craft", "metamorphic"],
         text=["Every MV hull takes an MV casing, a miniaturized frame, two stone insulators and a block of metamorphic "
               "stone. Build the turtle for the frames before you build many machines, and set a mechanical chisel to the "
               "insulator, because the hulls take dozens of them. In the crafting grid the stone takes the place of one "
               "iron plate.",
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
    quest("mv_motor", "MV Motor", 4, 9.5, item("gtceu:mv_electric_motor", 2), after=["aluminium", "odd2/magnet_supply", "bearing"],
          text="An assembler makes the motor, and it takes an oiled bearing from the alchemy table. The steel rod inside has to "
               "be magnetic, and only lightning can do that at this tier, from the sky or from a Tesla coil. Motors go "
               "into everything, so make them in batches of sixteen."),
    quest("mv_pump", "MV Pump", 6, 10, item("gtceu:mv_electric_pump"), after=["mv_motor", "blood/heart_valve", "gasket"],
          text="An MV pump beats with two heart valves from the blood altar, and a cut gasket seals it. An assembler makes it. "
               "Chemical reactors, mixers, centrifuges and ore washers take pumps, and so does the drilling rig."),
    gate("mv_assembler", "MV Assembler", 8, 4.75, item("gtceu:mv_assembler"), hide_lines=True,
         after=["mv_hull", "good_circuit", "mv_motor", "odd2/create", "miniature/logic_core", "etched_rod", "brewed_vial"],
         text=["Its robot arms and conveyor modules take MV mechanisms, and its core is a logic core. The arms take "
               "pistons, which take etched rods, and the conveyor modules take a vial of the brew of speed.",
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
    quest("drilling_rig", "Oil from the Void", 12, 4.75, item("gtceu:mv_fluid_drilling_rig"),
          after=["mv_chem", "mv_assembler"],
          text=["There is no ground below your island, but the fluid drilling rig still finds fluid there. "
                "Build it anywhere over the void. It needs an MV energy hatch and an output hatch.",
                "The vein below decides what you get. Every vein is 128 blocks wide, and most of them hold oil. "
                "If yours holds natural gas, build the rig 128 blocks further on.",
                "A prospector shows fluid veins only from HV on, so at MV you have to try a spot."]),
    quest("mv_ores", "Ores for MV", -2, 13, [item("gtceu:raw_cobaltite", 4), item("gtceu:raw_vanadium_magnetite", 4)],
          after=["sifting/iron_mesh"],
          text="Crushed diorite gives cobaltite and vanadium magnetite with an iron mesh or better. An orechid finds them "
               "too."),
    quest("platinum", "Platinum", 0, 13.75, item("gtceu:raw_platinum", 4),
          after=["mv_ores", "sifting/diamond_mesh", "sifting/rocks"],
          text="In the sieve, only a diamond mesh gives platinum pieces, and only from crushed diorite. Sift it compressed, "
               "because the pieces are rare."),
    quest("mv_storage", "Advanced Storage", 5.75, 1,
          [item("functionalstorage:netherite_upgrade"), item("toms_storage:ts.adv_wireless_terminal")],
          after=["good_circuit", "aluminium", "steam/steel_drawers", "sifting/terminal"], optional=True,
          text="The last drawer upgrade and the long range wireless terminal need aluminium plates and MV "
               "circuits here."),
]

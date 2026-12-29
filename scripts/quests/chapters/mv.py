from quest_data import challenge, check, fluid, gate, item, quest, reward

TITLE = "5. Medium Voltage"
ICON = "gtceu:mv_machine_hull"
GROUP = "milestone1"

QUESTS = [
    quest("aluminium", "Aluminium", -2.75, 0.25, item("gtceu:aluminium_ingot", 16),
          after=["lv/ebf", "lv/bender", "steam/create_mixer"], shape="gear",
          text="The electric blast furnace smelts aluminium dust into ingots. Feed those to an LV bender for plates. "
               "One MV hull takes about nine ingots, and one field of machine cores takes four hulls."),
    gate("glass_wool", "Glass Wool", 1, 6.5, item("odd:glass_wool", 16),
         after=["island/hammer", "steam/steel", "steam/compressor", "steam/alloy"],
         text=["Every printed phenolic board takes two tufts of glass wool for its fibre, and only a hammer "
               "makes them. Smelt sand into glass, put a block of glass on the ground and break it with a "
               "hammer. One block gives four tufts. A crook, a pickaxe and a macerator give none, so a wooden "
               "hammer from your first day is enough.",
               "To automate it, stand a Create deployer that holds a hammer in front of a glass block and set it to "
               "punch, then let a mechanical arm or a funnel put a new block there after each break. Feed the glass "
               "from a chest, and collect the wool with a funnel below. A line of eight deployers keeps up with an "
               "MV factory."]),
    gate("resin", "Molten Resin", 3.25, 3, fluid("odd:molten_resin", 1000),
         after=["island/crucible", "steam/rubber"],
         text=["Each pair of phenolic boards uses 250 mB of resin, and only a fired crucible melts sticky resin into a "
               "fluid. Put the crucible over a heat source, such as a torch or a lit furnace, drop sticky resin in "
               "it and take the fluid out with a bucket. One resin fills a quarter of a bucket.",
               "To automate it, run a hopper from the resin line into a fired crucible above a lava block or a "
               "furnace, and a pipe from the crucible to the assembler. The latex line from Steam Age already gives "
               "you the resin, so one crucible for each two assemblers is enough."]),
    gate("smoke", "Smoked Sawdust", 3, 4.75, item("odd:smoked_sawdust", 16), after=["aluminium"],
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
    gate("plunger", "Forged Plunger", 11, 3.75, item("odd:forged_plunger", 16), after=["aluminium"],
         text=["Every MV electric piston takes a plunger from a smithing table. Put a steel bolt in the left slot, "
               "an aluminium rod in the middle and an aluminium plate on the right. A smithing table is two iron "
               "ingots and four planks. A plain crafting table cannot do it.",
               "A smithing table has no inventory, so no hopper and no turtle can use it. To automate it, use an AE2 "
               "pattern. That is the intended route, and it is tested on a server. Encode a smithing pattern in "
               "the pattern encoding terminal, put it into a pattern provider that touches a molecular "
               "assembler, and ask the network for plungers. The assembler forges them from the bolts, rods "
               "and plates in the network with no player near it."]),
    gate("brewery", "Brewery Mash", 8.5, 16, fluid("odd:brewery_mash", 1000),
         after=["lv/power", "lv/circuit"],
         text=["The brewery turns oak logs and water into mash for the phenolic circuit-board line. An LV brewery "
               "runs this 16 EU/t recipe; every batch of boards needs it before the fermenter can do its part.",
               "To automate it, feed oak logs from a chest and water through a fluid pipe, power the LV brewery, and "
               "pipe its mash into an LV fermenter. Keep the output in a tank so the board line never waits for it."]),
    gate("fermenter", "Fermented Mash", 10, 15.25, fluid("odd:fermented_mash", 1000),
         after=["brewery"],
         text=["The fermenter turns brewery mash into the substrate used by every phenolic circuit-board batch. An LV "
               "fermenter runs this 16 EU/t recipe; a brewery "
               "cannot make this fluid on its own.",
               "To automate it, pipe brewery mash into an LV fermenter and route the fermented mash to the board "
               "assembler. A tank between them buffers both machines."]),
    gate("gas_collector", "Collected Air", -0.75, 17, fluid("odd:collected_air", 1000),
         after=["lv/power", "lv/circuit", "steam/lv_mechanism"],
         text=["The gas collector takes air from the overworld and supplies the phenolic-board line. "
               "It needs to run in "
               "the overworld; an imported tank is not a substitute for collecting it.",
               "To automate it, supply a fluid filter from a chest and power an LV gas collector. Pipe its output into "
               "an LV air scrubber. Keep the collector and scrubber loaded with the board line."]),
    gate("air_scrubber", "Scrubbed Air", 0.25, 14.25, fluid("odd:scrubbed_air", 1000),
         after=["gas_collector", "steam/lv_mechanism"],
         text=["The air scrubber uses charcoal dust to clean collected air. The phenolic-board assembler needs the "
               "scrubbed output, not raw air.",
               "To automate it, pipe collected air into an LV air scrubber, feed charcoal dust from a chest, and send "
               "the scrubbed air to the board assembler."]),
    quest("good_circuit", "Good Circuit", 11.5, 6, item("gtceu:good_electronic_circuit", 2),
          after=["blood/slate", "lv/assembler", "electronics/diodes", "lv/chem", "glass_wool", "resin",
                 "smoke", "brewery", "fermenter", "gas_collector", "air_scrubber"],
          hide_lines=True,
          text=["An LV assembler presses smoked sawdust and a blank slate from the blood altar with glue. "
                "Bond the blanks with molten resin, then feed them fermented mash and scrubbed air, one fluid "
                "per assembler step. One slate makes two bare boards. Etching each takes two tufts of glass wool.",
                "Its diodes take doped junctions from a mana pool, or a silicon wafer. Two magics, a glue pot and an "
                "assembler for one circuit."]),
    gate("carbon_sheet", "Carbon Sheet", -2.5, 10, item("odd:carbon_sheet", 8), after=["odd2/ore_anvil"],
         text=["Every craft of MV casings takes four carbon sheets, and only a falling anvil makes one. Lift "
               "an anvil above a block of coal and drop it. The block flattens into eight sheets. Craft the coal "
               "block from nine coal, and break the anvil's fall with nothing but the block.",
               "To automate it, put a coal block on the floor of a shaft and let a piston or a deployer place an anvil "
               "at the top, and a turtle or a mechanical arm lifts it back. The sheets come to rest around the "
               "block, so a funnel on each side collects them."]),
    gate("mv_casing", "MV Machine Casing", -0.25, 3.75,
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
    gate("mv_hull", "MV Machine Hull", 4.25, 7.25, item("gtceu:mv_machine_hull"),
         after=["mv_casing", "miniature/first_craft", "metamorphic"],
         text=["Every MV hull takes an MV casing, a miniaturized frame, two stone insulators and a block of "
               "metamorphic stone. Build the turtle for the frames before you build many machines, and set a "
               "mechanical chisel to the insulator, because the hulls take dozens of them. In the crafting grid the "
               "stone takes the place of one iron plate.",
               "Hatches, buses and transformers are made from this hull. The machines themselves take a core, and four hulls "
               "go into each field of cores. The chapter Miniaturization goes on from here."]),
    quest("mv_emitter", "MV Emitter", 18.25, 1.5, item("gtceu:mv_emitter"),
          after=["botania/elemental_runes", "good_circuit"],
          text="An assembler makes the emitter, and an LV assembler is enough. It takes a rune of fire and a rune of "
               "air."),
    quest("mv_sensor", "MV Sensor", 19.5, 4, item("gtceu:mv_sensor"),
          after=["botania/elemental_runes", "good_circuit", "aluminium"],
          text="The sensor takes a rune of water and a rune of earth. An assembler makes it, and so do your hands.",
          hide_lines=True),
    quest("mv_motor", "MV Motor", 2.75, 9.5, item("gtceu:mv_electric_motor", 2),
          after=["odd2/magnet_supply", "temper", "bearing"],
          text="Only an assembler makes the motor. It takes a tempered rod from a blast furnace and an oiled bearing "
               "from the alchemy table. The steel rod inside has to be magnetic, and only lightning can do that at "
               "this tier, from the sky or from a Tesla coil. Motors go into everything, so make them in batches of "
               "sixteen."),
    gate("plant_fibre", "Plant Fibre", 4.5, 19.25, item("odd:plant_fibre", 8), after=["island/crook", "island/string_mesh"],
         text=["A pump seals with plant fibre, and only a crook strips it. Break a jungle leaf block with a crook: "
               "one leaf in two gives a fibre. The crook from your first day is enough, and shears do nothing.",
               "To automate it, set a Create deployer that holds a crook to punch the leaves of a jungle tree, and "
               "plant the saplings back with a second deployer. A tree in a loaded chunk gives about as much fibre as "
               "a pump line takes."]),
    quest("mv_pump", "MV Pump", 8.25, 14, item("gtceu:mv_electric_pump"),
          after=["mv_motor", "blood/heart_valve", "plant_fibre", "gasket", "botania/brewed_vial"],
          text="An MV pump beats with two heart valves from the blood altar. Two bundles of plant fibre and a cut "
               "gasket seal it, and a vial of the brew of speed primes it. Only an assembler makes it. "
               "Chemical reactors, mixers, centrifuges and ore washers take pumps, and so does the drilling rig."),
    gate("mv_assembler", "MV Assembler", 15, 6.75, item("gtceu:mv_assembler"), hide_lines=True,
         after=["mv_hull", "good_circuit", "mv_motor", "odd2/create", "miniature/logic_core", "plunger",
                "etched_rod"],
         text=["Its robot arms and conveyor modules take MV mechanisms, and its core is a logic core. The arms take "
               "pistons, and a piston takes a forged plunger and an etched rod.",
               "Most of this tier's parts have an assembler recipe that saves material. Check the recipe viewer before you "
               "craft anything by hand from here on."]),
    quest("mv_power", "MV Power", 15, 8.75, item("gtceu:mv_steam_turbine"),
          after=["mv_hull", "good_circuit", "mv_motor", "miniature/thermal_core"],
          text=["MV is 128 EU per tick for each amp. A transformer turns four amps of LV into one of MV, and that is good "
                "enough for the first machines.",
                "Then pick a fuel. Steam is what you know. Natural gas from the void burns in a gas turbine. A machine that "
                "has too little power loses its progress, so watch the first long recipes."]),
    quest("ebf_mv", "A Stronger Furnace", 16.5, 9.5, item("gtceu:mv_energy_input_hatch", 2),
          after=["mv_power", "electronics/engraver", "mv_assembler"],
          text="Two MV energy hatches in place of the LV ones let the blast furnace smelt recipes of up to 480 EU per tick, "
               "such as kanthal. Everything else runs faster."),
    quest("mv_circuit_assembler", "MV Circuit Assembler", 18.75, 5.25, item("gtceu:mv_circuit_assembler"), shape="gear", size=1.25,
          after=["mv_emitter", "integrated", "miniature/kanthal"],
          text=["It needs an MV emitter and two advanced integrated circuits, which belong to the next tier. An LV circuit "
                "assembler makes them from your first chips, so nothing forbids it.",
                "It is also the machine that makes everything after it cheaper. Two good integrated circuits come from each "
                "phenolic board, and so from half a slate."]),
    quest("integrated", "Integrated Circuit", 18.25, 7.25, [item("gtceu:basic_integrated_circuit", 4), item("gtceu:lv_circuit_assembler")],
          after=["electronics/chips"],
          text=["A chip replaces a handful of tubes, and one chip makes two basic circuits. One wafer cuts into eight chips, one "
                "boule into sixteen wafers, and eight seeds grow one boule.",
                "So 256 circuits hang on four crystals that grew under a dripping stalactite."]),
    challenge("circuit_plant", "The Circuit Plant", 19.25, 7.75, [check(), item("gtceu:good_integrated_circuit", 16)],
              after=["integrated", "electronics/litho_line"], icon="gtceu:good_integrated_circuit",
              text=["Join the lines: wafers from the light pool, slates from the altar, junctions from the mana pool, cable "
                    "from the latex pool.",
                    "Each has its own rhythm. The altar is slow and steady, the pool is quick and runs dry, the crystals come "
                    "at random. Put a buffer behind each of them that lasts as long as its worst pause.",
                    "Failure: a network that orders all circuits at once drains every buffer, and then the slowest line "
                    "decides. Keep a stock and refill it, instead of ordering when you need them."],
              choice=[reward("ae2:logic_processor", 8), reward("odd:developed_wafer", 8), reward("bloodmagic:blankslate", 16)]),
    quest("mv_chem", "MV Chemical Reactor", 15, 11, item("gtceu:mv_chemical_reactor"), after=["mv_hull", "good_circuit", "mv_pump", "miniature/reaction_core"], hide_lines=True,
          text="It runs the same recipes as the LV one, faster, and some that need more power. Polyethylene "
               "saves half of the glue in hulls and three quarters of the gallium in junction diodes."),
    quest("polyethylene", "Polyethylene", 15, 1.5, item("gtceu:polyethylene_plate", 8),
          after=["miniature/core_stock", "good_circuit"],
          text=["Ethylene and oxygen in a chemical reactor. Ethylene comes from ethanol, which wood tar and plants give, or "
                "from oil.",
                "The fluid insulates hulls and diodes, and the sheets go into pipes and casings. This is where the "
                "pack changes from smithing to chemistry."]),
    quest("milestone", "Milestone 1 Complete", 20.75, 14.25, check(), shape="gear", size=2,
          after=["ae2/autocraft", "integrated", "mv_chem", "mv_motor", "mv_sensor", "miniature/automate", "pocket/large_room"],
          text=["Look around. There is a kiln, a cave of crystals, a pool that eats latex, a rod that waits for a storm, an "
                "altar, and a factory inside a box.",
                "This is the end of the first stretch. High Voltage goes on, with stainless steel and a new coin."]),
    quest("drilling_rig", "Oil from the Void", 18, 9.75, item("gtceu:mv_fluid_drilling_rig"),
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
    quest("platinum", "Platinum", 0, 13, item("gtceu:raw_platinum", 4),
          after=["mv_ores", "sifting/diamond_mesh", "sifting/rocks"],
          text="In the sieve, only a diamond mesh gives platinum pieces, and only from crushed diorite. Sift it compressed, "
               "because the pieces are rare."),
    quest("mv_storage", "Advanced Storage", 14, 1,
          [item("functionalstorage:netherite_upgrade"), item("toms_storage:ts.adv_wireless_terminal")],
          after=["good_circuit", "aluminium", "steam/steel_drawers", "sifting/terminal"], optional=True,
          text="The last drawer upgrade and the long range wireless terminal need aluminium plates and MV "
               "circuits here."),
    gate("bearing", "Oiled Bearings", -1, 11.25, [item("bloodmagic:alchemytable"), item("odd:oiled_bearing", 8)],
         after=["aluminium", "blood/slate", "blood/weak_orb"],
         text=["Every MV motor takes an oiled bearing, and the pack has no other recipe for the motor. Put two steel "
               "rings and a bottle of plant oil into the alchemy table, with a weak blood orb in its slot, and four "
               "bearings come out for 500 life essence. The table makes the plant oil too, from two wheat and bone "
               "meal. Motors go into everything, so a factory needs hundreds of bearings.",
               "Automate it with hoppers or pipes. One feeds the rings and the oil into the six input slots, and one "
               "takes the bearings from the output. A pipe with a filter for each ingredient keeps the slots from "
               "filling with the wrong thing. The orb draws life essence from your soul network, so keep the "
               "network full."]),
    gate("gasket", "Cut Gaskets", 2.25, 11.25,
         [item("bloodmagic:alchemicalreactionchamber"), item("odd:cut_gasket", 4)],
         after=["bearing", "blood/ritual_stones"],
         text=["Every MV pump takes a cut gasket, besides its two heart valves. Put a rubber plate into the Alchemical "
               "Reaction Chamber and a cutting fluid into its tool slot, and the plate becomes a gasket. The fluid "
               "wears down with every cut. The table makes basic cutting fluid from plant oil, redstone, gunpowder, "
               "sugar, coal dust and a bottle of water, and the chamber itself takes a magician's blood orb and "
               "infused slates.",
               "Hoppers and pipes fill and empty the chamber. Feed the plates from a chest and take the gaskets from "
               "the output. The tool wears out, so put a stack of cutting fluids in a chest and let a hopper top up "
               "the tool slot when one is gone."]),
    gate("etched_rod", "Etched Rods", 5.25, 14.25, [item("bloodmagic:arcaneashes"), item("odd:etched_rod", 8)],
         after=["gasket"],
         text=["Every MV piston takes one etched rod and one forged plunger in place of its two aluminium rods. Make "
               "arcane ashes on the alchemy table, draw a circle with them on the ground, and throw an aluminium rod "
               "and a slate vial into it. The circle changes both into an etched rod and uses up part of the ashes. "
               "A blank slate and five glass make eight slate vials on the table.",
               "A circle works once, so something has to draw it again for every rod. A turtle can do that: it places "
               "the ashes on the floor below it and then drops the rod and the vial down onto the circle. A second "
               "turtle or a hopper collects the rod. Keep a stock of ashes, because every craft wears them down."]),
    # No place beside the hull is free for a gate at its full size, so this one is drawn smaller.
    gate("metamorphic", "Metamorphic Stone", 2.5, 8.25, [item("botania:marimorphosis"), check()], size=1,
         after=["botania/elemental_runes", "botania/apothecary"],
         text=["Every MV hull takes a block of metamorphic stone. A marimorphosis turns the stone around it into "
               "metamorphic stone, one block at a time, when a pool near it has the mana. The biome decides which of "
               "the eight kinds you get, and a hull takes any of them. Tick this quest when the first block lies in "
               "the flower's range.",
               "Stone has to come to the flower and the new blocks have to leave. A cobblestone generator with a "
               "furnace makes the stone. A turtle sets it around the flower, checks each block with inspect, which "
               "tells plain stone from metamorphic, and digs the ones that changed. Only one in eight stones becomes "
               "the kind that the biome favours, so give the flower many blocks at once."]),
]

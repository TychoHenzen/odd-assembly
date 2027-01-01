from quest_data import gate, item, quest

FACTORY_QUESTS = [
    quest("good_circuit", "Good Circuit", 11.953125, 11.453125, item("gtceu:good_electronic_circuit", 2),
          after=["blood/slate", "lv/assembler", "electronics/diodes", "lv/chem", "glass_wool", "resin",
                 "smoke", "glue_bead", "brewery", "fermenter", "gas_collector", "air_scrubber"],

          text=["Its phenolic circuit board starts with an LV assembler pressing a blank slate from the blood altar "
                "and smoked sawdust with glue. The remaining LV assembler steps bond the fibre, ferment the board "
                "and add scrubbed air, using one fluid input per step. One slate makes two boards. "
                "The etching then takes two tufts of glass wool.",
                "Its diodes take doped junctions from a mana pool, or a silicon wafer. Two magics, a glue pot and an "
                "assembler for one circuit."]),
    gate("carbon_sheet", "Carbon Sheet", 5.484375, 16.0, item("odd:carbon_sheet", 8), after=["odd2/ore_anvil"],
         text=["Every craft of MV casings takes four carbon sheets, and only a falling anvil makes one. Lift "
               "an anvil above a block of coal and drop it. The block flattens into eight sheets. Craft the coal "
               "block from nine coal, and break the anvil's fall with nothing but the block.",
               "To automate it, put a coal block on the floor of a shaft and let a piston or a deployer place an anvil "
               "at the top, and a turtle or a mechanical arm lifts it back. The sheets come to rest around the "
               "block, so a funnel on each side collects them."]),
    gate("mv_casing", "MV Machine Casing", 5.484375, 17.875,
         [item("gtceu:mv_machine_casing", 3), item("gtceu:lv_extruder")],
         after=["aluminium", "steam/lv_casing", "carbon_sheet", "steam/rock_crusher", "steam/forge_hammer"],

         text=["Each batch of MV casings takes four long steel rods. An LV extruder makes them from steel ingots. "
               "Ordinary steel rods still have their early crafting routes.",
               "To automate the rods, keep a rod extruder mold in the extruder, feed steel ingots from a chest with "
               "a hopper or conveyor, and route the rods from its output into a chest with a filtered pipe. "
               "Keep it powered.",
               "The MV casing line keeps the spout and washing fan from the LV line, then uses a wall of six by six "
               "mechanical crafters. One craft takes 23 aluminium plates, one forged steel plate, four carbon sheets, "
               "four long steel rods and four brass casings, and gives three casings.",
               "Feed aluminium plates by belt under the spout with 100 mB of lava, then through the fan blowing "
               "across water. Route each quenched plate back to the crafter array's top-left recipe cell.",
               "The wall needs 72 stress units for each RPM. Eleven more crafters turn your LV wall into this one, "
               "but a second wall lets you make both casings at once.",
               "Feed the other cells from behind as you did with the LV wall. All 36 cells are in use, so it needs "
               "no slot covers."]),
    gate("mv_hull", "MV Machine Hull", 7.953125, 17.875, item("gtceu:mv_machine_hull"),
         after=["mv_casing", "miniature/first_craft", "metamorphic"],
         text=["Every MV hull takes an MV casing, a miniaturized frame, two stone insulators and a block of "
               "metamorphic stone. Build the turtle for the frames before you build many machines, and set a "
               "mechanical chisel to the insulator, because the hulls take dozens of them. In the crafting grid the "
               "stone takes the place of one iron plate.",
               "Hatches, buses and transformers are made from this hull. The machines themselves take a core, and "
               "four hulls go into each field of cores. The chapter Miniaturization goes on from here."]),
    quest("mv_emitter", "MV Emitter", 13.328125, 11.453125, item("gtceu:mv_emitter"),
          after=["botania/elemental_runes", "good_circuit"],
          text="An assembler makes the emitter, and an LV assembler is enough. It takes a rune of fire and a rune of "
               "air."),
    quest("mv_sensor", "MV Sensor", 8.921875, 0.5, item("gtceu:mv_sensor"),
          after=["botania/elemental_runes", "good_circuit", "aluminium"],
          text="The sensor takes a rune of water and a rune of earth. An assembler makes it, and so do your hands."),
    quest("mv_motor", "MV Motor", 18.328125, 24.25, item("gtceu:mv_electric_motor", 2),
          after=["odd2/magnet_supply", "temper", "bearing", "electromagnetic_separator"],
          text="Only an assembler makes the motor. It takes a tempered rod, an oiled bearing from the alchemy table, "
               "and separated magnetite. Lightning from the sky or a Tesla coil magnetizes the steel rod. "
               "Motors go into everything, so make them in batches of sixteen."),
    gate("plant_fibre", "Plant Fibre", 7.078125, 24.25, item("odd:plant_fibre", 8),
         after=["island/crook", "island/string_mesh"],
         text=["A pump seals with plant fibre, and only a crook strips it. Break a jungle leaf block with a crook: "
               "one leaf in two gives a fibre. The crook from your first day is enough, and shears do nothing.",
               "To automate it, set a Create deployer that holds a crook to punch the leaves of a jungle tree, and "
               "plant the saplings back with a second deployer. A tree in a loaded chunk gives about as much fibre "
               "as a pump line takes."]),
    quest("mv_pump", "MV Pump", 8.8125, 24.25, item("gtceu:mv_electric_pump"),
          after=["mv_motor", "blood/heart_valve", "plant_fibre", "gasket", "botania/brewed_vial"],
          text="An MV pump beats with two heart valves from the blood altar. Two bundles of plant fibre and a cut "
               "gasket seal it, and a vial of the brew of speed primes it. Only an assembler makes it. "
               "Chemical reactors, mixers, centrifuges and ore washers take pumps, and so does the drilling rig."),
]

from quest_data import challenge, check, gate, item, quest, route

QUESTS = [
    # Lightning
    quest("magnetic", "Steel That Points North", -0.75, 6.5, item("minecraft:lightning_rod"),
          after=["lychee", "lv/motor"],
          subtitle="A storm first, then a coil",
          text=["Every MV motor takes a magnetic steel rod, and steel is too hard for a small polarizer. Only an HV "
                "polarizer "
                "can do it. Before that you need a much stronger field, and the first one comes from the sky."]),
    route("storm_steel", "Wait for the Storm", 0.75, 11.25, item("gtceu:magnetic_steel_rod", 16), after=["magnetic"],
          text=["Lightning in a lightning rod magnetizes steel rods that lie next to it, sixteen for each strike. It "
                "destroys everything else that lies there.",
                "The site is the same one that charges certus quartz, and the turtle program is strike steel. It is "
                "free, "
                "and it depends on the weather. One storm can fill a chest, and then nothing happens for days."]),
    route("tesla_steel", "Bring Your Own Lightning", 2.75, 9.5,
          [item("createaddition:tesla_coil"), item("gtceu:magnetic_steel_rod", 4)],
          after=["storm_steel", "steam/crafters"],
          text=["The Tesla coil needs a magnetic steel rod in its recipe, and the first one comes from a storm. "
                "Once you have it, a coil over a belt or a depot magnetizes steel rods for 8000 FE each, which is "
                "2000 EU. Connect it to a GregTech cable.",
                "It works in any weather and as fast as you can feed it, but it takes a lot of LV power. Start with "
                "one "
                "coil and count your turbines before you build the second."]),
    gate("magnet_supply", "A Supply of Magnets", 4.75, 9.5,
         item("gtceu:magnetic_steel_rod", 32), after=["storm_steel", "tesla_steel"],
         any_of=True,
         text="Most MV machines have a motor or two, and pistons, pumps, arms and conveyors hide more of them. Set the "
              "supply up now, so that motors never hold you up."),
    challenge("storm_farm", "Harvest a Thunderstorm", 2.75, 11.25, check(), after=["storm_steel", "ae2/charged_turtle"],
              icon="minecraft:lightning_rod",
              text=["Storms are rare and short, so the number of rods decides what you get out of one. Build a row "
                    "of sites, "
                    "each with its own turtle, some for steel and some for certus quartz.",
                    "Failure: the items lie in the open while they wait. The turtle picks them up every twenty "
                    "seconds and "
                    "lays them out again, but only while its chunk is loaded. Give each of them a chunk controller.",
                    "Tick this quest when a storm passed over your farm and you were not there."]),

    # Bigger tables and the MV mechanism
    quest("extended", "Bigger Crafting Tables", 1.25, 7, item("extendedcrafting:basic_table"),
          after=["plate_anvil"],
          text="Extended Crafting has tables for recipes that do not fit a normal crafting table. The basic table is "
               "a 3x3 grid, and every bigger table is built from the one before it."),
    quest("auto_table", "Basic Auto Table", 2.75, 8.25, item("extendedcrafting:basic_auto_table"),
          after=["extended", "lv/circuit"],
          text="An auto table crafts by itself. Give it power, save a recipe in it, and let pipes or hoppers bring the "
               "items and take the result."),
    quest("advanced_table", "Advanced Crafting Table", 3.25, 7, item("extendedcrafting:advanced_table"),
          after=["extended", "mv/aluminium"],
          text="The 5x5 table takes a block of aluminium, so it belongs to MV."),
    quest("advanced_auto_table", "Advanced Auto Table", 4.75, 7.75, item("extendedcrafting:advanced_auto_table"),
          after=["advanced_table", "mv/good_circuit"],
          text="This is the 5x5 table that crafts by itself. It takes MV circuits."),
    gate("harness", "Wiring Harness", 4.75, 6.25, item("odd:wiring_harness", 2), after=["advanced_table", "create"],
         text=["The middle of every machine core is a wiring harness: copper cables, rubber plates, small springs, "
               "four LV "
               "circuits and one MV mechanism, all in one recipe of 25 cells.",
               "One harness makes four cores and so four machines. That does not sound like much until you see that it "
               "pulls on five of your lines at once. If one of them is weak, you find out here."]),
    challenge("harness_line", "Feed Twenty-Five Cells", 6.25, 7, [check(), item("odd:wiring_harness", 8)],
              after=["harness", "advanced_auto_table"], icon="extendedcrafting:advanced_auto_table",
              text=["Problem: a pattern of nine kinds of things fits a pattern provider, and a grid of 25 cells does "
                    "not "
                    "fit a molecular assembler.",
                    "Save the recipe in the auto table. Then a filtered pipe for each ingredient keeps it fed, and the "
                    "table sorts the items into the right cells itself.",
                    "Failure: one ingredient that comes too fast fills every free cell and blocks the others. Limit "
                    "each "
                    "pipe to the amount of one craft, or use a separate buffer chest that releases a whole set at a "
                    "time."]),
    quest("create", "MV Mechanism", 3.25, 5.75, item("odd:mv_mechanism", 4),
          after=["steam/lv_mechanism", "mv/aluminium"],
          text=["Every MV robot arm, every MV conveyor module and every wiring harness takes one MV mechanism.",
                "Start with an aluminium plate. Deployers add a small aluminium gear, a small aluminium spring and a "
                "copper cable, and then a press closes it. The part goes through all of this twice.",
                "To automate it, use the line of three deployers and a press from the LV mechanism. Let the belt bring "
                "the part back to the first deployer, and let a funnel with a filter take the finished mechanisms "
                "off."]),
]

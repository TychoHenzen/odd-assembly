from quest_data import challenge, check, gate, item, quest, reward, route

TITLE = "Crafting in the World"
ICON = "minecraft:campfire"
GROUP = "odd"

QUESTS = [
    # Anvils
    quest("lychee", "Crafting in the World", -2.25, 3, item("allthecompressed:gravel_1x"),
          after=["island/logs"], shape="gear",
          subtitle="No table, no machine",
          text=["Many parts of this pack are not made in any machine. Something falls, burns, soaks, drips or explodes, and "
                "the block or item that was there becomes another one. This chapter collects these crafts.",
                "Each of them is easy to do once by hand and awkward to do a thousand times. A pattern in a storage "
                "network cannot do them for you, so every one asks for a small machine of your own design.",
                "Look up an item in the recipe viewer to see which of these crafts makes it."]),
    quest("ore_anvil", "Cracking Stones", 4, 3, [item("minecraft:anvil"), item("gtceu:crushed_iron_ore", 4)],
          after=["plate_anvil"], subtitle="Gravity is free",
          text=["Put down a block of compressed gravel and let an anvil fall on it. The gravel breaks into one or two pieces "
                "of crushed ore: iron, copper, tin, sphalerite or lead.",
                "Compressed crushed andesite, diorite and granite break into other ores. Granite is the best one for bronze, "
                "because it gives cassiterite and tetrahedrite.",
                "A sieve finds about as much metal in the same block and also gives coal, flint and gems. The anvil needs "
                "no mesh, and the ore is already crushed. It can go straight into the wash of an encased fan."]),
    quest("plate_anvil", "Eight Plates at a Blow", 0, 3, [item("gtceu:bronze_block"), item("gtceu:bronze_plate", 16)],
          after=["lychee", "steam/compressor"],
          text=["An anvil that lands on a block of metal flattens it into eight plates, and one ingot of the nine is lost. A "
                "hammer in your hand wastes half of the metal. The anvil is made of plates itself, so press the first "
                "ones in the steam compressor.",
                "It works for iron, wrought iron, copper, tin, bronze, steel, lead, silver, gold and invar. Your first "
                "bronze and steel machines need plates by the stack. Aluminium plates need an LV bender instead."]),
    challenge("anvil_line", "A Drop Hammer", 8, 3, check(), after=["steam/mechanical_press"],
              icon="create:sticky_mechanical_piston",
              text=["Problem: the anvil has to go up again after every blow, and a new block has to slide in under it.",
                    "With pistons: push the anvil sideways over an open shaft, let it fall, and lift it back with a second "
                    "piston under the landing place. With a turtle: it digs the anvil with a pickaxe, places it higher up "
                    "and lets it drop. With Create: a deployer places the block, and a funnel collects the plates.",
                    "An anvil that falls gets damaged now and then and breaks in the end. Keep a chest of spares in the loop, "
                    "or the line stops one night without telling you. Tick this quest when 64 plates came out by themselves."],
              choice=[reward("minecraft:anvil", 2), reward("create:brass_funnel", 4), reward("minecraft:sticky_piston", 8)]),

    # The clamp kiln
    quest("kiln", "The Clamp Kiln", 8, -0.75, [item("minecraft:campfire", 4), item("odd:unfired_coke_bricks", 4)],
          after=["lychee"], subtitle="Smoke, not fire",
          text=["No furnace bakes the bricks of a coke oven. Craft unfired coke bricks from compressed coke clay, put them "
                "down as blocks and light a campfire under them. The smoke bakes each block after a while, often about a "
                "minute.",
                "Smoke passes through two layers of bricks and no more. A kiln therefore grows wide and never high: a row "
                "of ten campfires with twenty bricks above it works as well as it looks."]),
    gate("coke_bricks", "Coke Oven Bricks", 12, -3, item("gtceu:coke_oven_bricks", 26), after=["kiln"],
         text=["A coke oven takes 25 blocks of bricks, and its controller takes four more. This is your first real batch, "
               "so lay it out as a wide floor of campfires and bake it in one go.",
               "Rain puts no campfire out, but water does. Do not stand on them either."]),
    quest("firebricks", "Firebricks", 10, 0.75, item("gtceu:firebricks", 32), after=["kiln", "plate_anvil"],
          text=["Fireclay is brick dust and clay dust. A compressor presses it, four pieces make an unfired block, and the "
                "kiln bakes it.",
                "You need them for the primitive blast furnace now, and for much longer than that. Every batch of heating "
                "coils takes three blocks, and every batch of thermal machine cores takes more. Do not tear the kiln down."]),
    challenge("kiln_line", "A Kiln That Runs Itself", 22, 2.25, [check(), item("gtceu:firebricks", 64)],
              after=["miniature/turtle"], icon="odd:unfired_firebricks",
              text=["Problem: each brick is ready at its own time. Somebody has to look, take out the baked ones, leave the "
                    "raw ones and fill the gaps.",
                    "With a turtle: give it a pickaxe, put it at the end of the row, one block above the bricks, with "
                    "supplies on top of it and a chest below it. Type tend fire 8 for a row of eight, or tend coke 8.",
                    "With Create: a row of deployers places the bricks, and drills on a slow gantry take them away. Drills "
                    "cannot tell raw from baked, so let the gantry run only every few minutes. A block that breaks too early "
                    "drops as an unfired one, and a filter sends it back to the start.",
                    "Long rows beat fast ones. The baking time never changes, so only more campfires give more bricks."]),
    quest("mud_clay", "Clay from Dirt", 12, -0.75, [item("minecraft:mud", 8), item("minecraft:clay_ball", 32)], after=["kiln"],
          optional=True,
          text=["Smoke also dries mud into clay. Dirt in a barrel of water becomes mud, and a dry block of clay breaks into "
                "four balls.",
                "The sieve gives clay too, but not at the rate that a firebrick line eats it. A second row of campfires with "
                "the program tend clay solves this for good."]),

    # Pools
    gate("pools", "Pools", 8, 6.75, item("gtceu:resin_circuit_board", 4),
         after=["steam/latex", "diamonds", "steam/macerator"],
         subtitle="Everything starts by getting wet",
         text=["Pour a bucket of latex into a hole and throw wood plates in. Each plate soaks for two seconds and comes out "
               "as a resin circuit board. Every electronic circuit of LV starts here, and nothing else makes the board.",
               "The plates soak one after the other. Now and then one of them takes the last of the latex with it, and the "
               "pool is empty. A bucket lasts for about eight boards.",
               "Dig the hole one block deep, with a solid floor. Items sink, and they do not come back from a deep one."]),
    route("cable_pool", "Dipped Cables", 12, 9, item("gtceu:tin_single_cable", 16), after=["pools", "steam/alloy"],
          text=["Bare tin, copper and red alloy wire comes out of latex as finished cable. A bucket covers about three wires.",
                "It needs no sulfur, no press and no power. The price is latex, because the same bucket makes more rubber "
                "if you process it."]),
    route("cable_rubber", "Pressed Cables", 14, 11.25, [item("gtceu:rubber_plate", 16), item("gtceu:tin_single_cable", 16)],
          after=["steam/rubber"],
          text=["The usual way: a wire and a rubber plate make a cable. An extractor and an alloy smelter get more rubber "
                "out of the same latex.",
                "It takes three machines and sulfur. This is the better way for thick cables, which no pool can make."]),
    quest("cables", "Wired Up", 16, 9.75, item("gtceu:red_alloy_single_cable", 8), after=["cable_pool", "cable_rubber"], any_of=True,
          text="Either way works, and most factories end up with both: a pool for the thin cables and rubber for everything "
               "else. Red alloy cable goes into the computers of your machines."),
    challenge("pool_line", "Keep the Pool Full", 10, 5.25, [check(), item("gtceu:resin_circuit_board", 32)],
              after=["pools", "miniature/turtle"], icon="odd:latex_bucket",
              text=["Problem: nobody knows which board empties the pool. A line that pours on a timer wastes latex or runs "
                    "dry.",
                    "With a turtle: put it in front of the hole, with supplies and full buckets above it and a chest below "
                    "it. Type dip boards, dip tin, dip copper, dip red_alloy, dip wood or dip wafers. It looks at the pool "
                    "before each dip.",
                    "With Create: a pump that ends in an open pipe pours a new pool as soon as the hole is empty. Drop the "
                    "plates in slowly, and collect them with something that has a filter, because a plain hopper "
                    "swallows dry plates as well as wet ones.",
                    "Build it with room to grow. The same pool design comes back for creosote, for hot metal and for the "
                    "photoresist of your first chips."],
              choice=[reward("odd:latex_bucket", 4), reward("create:mechanical_pump", 2), reward("minecraft:hopper", 8)]),
    quest("treated_wood", "Pickled Planks", 10, 6.75, item("gtceu:treated_wood_planks", 16),
          after=["pools", "steam/coke_oven"], optional=True,
          text="A pool of creosote turns any planks into treated wood. The coke oven makes more creosote than you will ever "
               "burn, so this is a good use for it."),

    # Blasts
    quest("diamonds", "Industrial Diamonds", 6, 5.25, [item("minecraft:diamond", 4), item("gtceu:powderbarrel")],
          after=["plate_anvil"], subtitle="Stand back",
          text=["An explosion turns coal blocks into diamonds. Two coal blocks give one diamond, and one blast gives at "
                "most four.",
                "Dig a hole of one block and put obsidian on its other five sides. Put a powderbarrel into the hole, "
                "click it with a flint and steel, throw eight coal blocks in and run. TNT works as well."]),
    gate("clad", "Explosion-Clad Steel", 14, 5.25, item("odd:clad_steel", 12), after=["mv/aluminium"],
         text=["No furnace joins aluminium and steel, but a blast welds them. One block of each gives three blocks of clad "
               "steel, and one blast welds at most four pairs.",
               "Every field that builds forge cores or thermal cores takes ten blocks for its lid and its floor. So a blast "
               "of twelve is just enough for four benders, lathes or furnaces.",
               "Throw in exactly four blocks of each metal. The blast destroys everything above that."]),
    quest("diamond_turtle", "Automate the Diamonds", 12, 3.75, item("computercraft:turtle_advanced"),
          after=["diamonds", "miniature/turtle"],
          text=["Use an advanced turtle, because a blast destroys a normal one. Put it in front of the open side of the "
                "hole, facing it, and put one chest behind the turtle. Leave the other sides of the turtle free, "
                "because the blast reaches a little around it.",
                "Put a flint and steel, coal blocks and powderbarrels into the chest. Open the turtle and type "
                "blast diamonds, or blast diamonds 10 to stop after ten blasts. The diamonds go into the same chest."]),
    challenge("clad_line", "Blasting on Schedule", 16, 4.5, [check(), item("odd:clad_steel", 32)],
              after=["clad", "diamond_turtle"], icon="gtceu:powderbarrel",
              text=["Problem: the blast wants exact numbers. Too few blocks waste the powder, and too many waste the metal.",
                    "With a turtle: the diamond blaster does this too. Fill its chest with aluminium blocks, steel blocks "
                    "and powderbarrels and type blast clad.",
                    "Without one: a dropper that holds four and four, a deployer with the flint and steel, and a water "
                    "curtain that carries the blocks out after the smoke is gone.",
                    "The powder is the slow part. Gunpowder comes from the mob farm, so link the two before you order "
                    "twenty machines."]),

    # Lightning
    quest("magnetic", "Steel That Points North", 0, 8.25, item("minecraft:lightning_rod"), after=["lychee", "lv/motor"],
          subtitle="A storm first, then a coil",
          text=["Every MV motor takes a magnetic steel rod, and steel is too hard for a small polarizer. Only an HV polarizer "
                "can do it. Before that you need a much stronger field, and the first one comes from the sky."]),
    route("storm_steel", "Wait for the Storm", 2, 12.75, item("gtceu:magnetic_steel_rod", 16), after=["magnetic"],
          text=["Lightning in a lightning rod magnetizes steel rods that lie next to it, sixteen for each strike. It "
                "destroys everything else that lies there.",
                "The site is the same one that charges certus quartz, and the turtle program is strike steel. It is free, "
                "and it depends on the weather. One storm can fill a chest, and then nothing happens for days."]),
    route("tesla_steel", "Bring Your Own Lightning", 4, 11,[item("createaddition:tesla_coil"), item("gtceu:magnetic_steel_rod", 4)],
          after=["storm_steel", "steam/crafters"],
          text=["The Tesla coil needs a magnetic steel rod in its recipe, and the first one comes from a storm. "
                "Once you have it, a coil over a belt or a depot magnetizes steel rods for 8000 FE each, which is "
                "2000 EU. Connect it to a GregTech cable.",
                "It works in any weather and as fast as you can feed it, but it takes a lot of LV power. Start with one "
                "coil and count your turbines before you build the second."]),
    gate("magnet_supply", "A Supply of Magnets", 6, 11,item("gtceu:magnetic_steel_rod", 32), after=["storm_steel", "tesla_steel"],
         any_of=True,
         text="Most MV machines have a motor or two, and pistons, pumps, arms and conveyors hide more of them. Set the "
              "supply up now, so that motors never hold you up."),
    challenge("storm_farm", "Harvest a Thunderstorm", 4, 12.75, check(), after=["storm_steel", "ae2/charged_turtle"],
              icon="minecraft:lightning_rod",
              text=["Storms are rare and short, so the number of rods decides what you get out of one. Build a row of sites, "
                    "each with its own turtle, some for steel and some for certus quartz.",
                    "Failure: the items lie in the open while they wait. The turtle picks them up every twenty seconds and "
                    "lays them out again, but only while its chunk is loaded. Give each of them a chunk controller.",
                    "Tick this quest when a storm passed over your farm and you were not there."]),

    # Bigger tables and the MV mechanism
    quest("extended", "Bigger Crafting Tables", 2, 7.5, item("extendedcrafting:basic_table"),
          after=["plate_anvil"],
          text="Extended Crafting has tables for recipes that do not fit a normal crafting table. The basic table is "
               "a 3x3 grid, and every bigger table is built from the one before it."),
    quest("auto_table", "Basic Auto Table", 4, 9.75, item("extendedcrafting:basic_auto_table"),
          after=["extended", "lv/circuit"],
          text="An auto table crafts by itself. Give it power, save a recipe in it, and let pipes or hoppers bring the "
               "items and take the result."),
    quest("advanced_table", "Advanced Crafting Table", 4, 8.25, item("extendedcrafting:advanced_table"),
          after=["extended", "mv/aluminium"],
          text="The 5x5 table takes a block of aluminium, so it belongs to MV."),
    quest("advanced_auto_table", "Advanced Auto Table", 6, 9, item("extendedcrafting:advanced_auto_table"),
          after=["advanced_table", "mv/good_circuit"],
          text="This is the 5x5 table that crafts by itself. It takes MV circuits."),
    gate("harness", "Wiring Harness", 6, 7.5, item("odd:wiring_harness", 2), after=["advanced_table", "create"],
         text=["The middle of every machine core is a wiring harness: copper cables, rubber plates, small springs, four LV "
               "circuits and one MV mechanism, all in one recipe of 25 cells.",
               "One harness makes four cores and so four machines. That does not sound like much until you see that it "
               "pulls on five of your lines at once. If one of them is weak, you find out here."]),
    challenge("harness_line", "Feed Twenty-Five Cells", 8, 9, [check(), item("odd:wiring_harness", 8)],
              after=["harness", "advanced_auto_table"], icon="extendedcrafting:advanced_auto_table",
              text=["Problem: a pattern of nine kinds of things fits a pattern provider, and a grid of 25 cells does not "
                    "fit a molecular assembler.",
                    "Save the recipe in the auto table. Then a filtered pipe for each ingredient keeps it fed, and the "
                    "table sorts the items into the right cells itself.",
                    "Failure: one ingredient that comes too fast fills every free cell and blocks the others. Limit each "
                    "pipe to the amount of one craft, or use a separate buffer chest that releases a whole set at a time."]),
    quest("create", "MV Mechanism", 4, 6.75, item("odd:mv_mechanism", 4),
          after=["steam/lv_mechanism", "mv/aluminium"],
          text=["Every MV robot arm, every MV conveyor module and every wiring harness takes one MV mechanism.",
                "Start with an aluminium plate. Deployers add a small aluminium gear, a small aluminium spring and a "
                "copper cable, and then a press closes it. The part goes through all of this twice.",
                "To automate it, use the line of three deployers and a press from the LV mechanism. Let the belt bring "
                "the part back to the first deployer, and let a funnel with a filter take the finished mechanisms "
                "off."]),
]

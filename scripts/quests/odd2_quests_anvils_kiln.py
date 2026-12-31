from quest_data import challenge, check, gate, item, quest, reward

QUESTS = [
    # Anvils
    quest("lychee", "Crafting in the World", -2.25, 1.5, item("allthecompressed:gravel_1x"),
          after=["island/logs"], shape="gear",
          subtitle="No table, no machine",
          text=["Many parts of this pack are not made in any machine. Something falls, burns, soaks, drips or "
                "explodes, and "
                "the block or item that was there becomes another one. This chapter collects these crafts.",
                "Each of them is easy to do once by hand and awkward to do a thousand times. A pattern in a storage "
                "network cannot do them for you, so every one asks for a small machine of your own design.",
                "Look up an item in the recipe viewer to see which of these crafts makes it."]),
    quest("ore_anvil", "Cracking Stones", 2.75, 2, [item("minecraft:anvil"), item("gtceu:crushed_iron_ore", 4)],
          after=["plate_anvil"], subtitle="Gravity is free",
          text=["Put down a block of compressed gravel and let an anvil fall on it. The gravel breaks into one or "
                "two pieces "
                "of crushed ore: iron, copper, tin, sphalerite or lead.",
                "Compressed crushed andesite, diorite and granite break into other ores. Granite is the best one for "
                "bronze, "
                "because it gives cassiterite and tetrahedrite.",
                "A sieve finds about as much metal in the same block and also gives coal, flint and gems. The anvil "
                "needs "
                "no mesh, and the ore is already crushed. It can go straight into the wash of an encased fan."]),
    quest("plate_anvil", "Eight Plates at a Blow", -0.75, 2,
          [item("gtceu:bronze_block"), item("gtceu:bronze_plate", 16)],
          after=["lychee", "steam/compressor"],
          text=["An anvil that lands on a block of metal flattens it into eight plates, and one ingot of the nine is "
                "lost. A "
                "hammer in your hand wastes half of the metal. The anvil is made of plates itself, so press the first "
                "ones in the steam compressor.",
                "It works for iron, wrought iron, copper, tin, bronze, steel, lead, silver, gold and invar. Your first "
                "bronze and steel machines need plates by the stack. Aluminium plates need an LV bender instead."]),
    challenge("anvil_line", "A Drop Hammer", 6.25, 2, check(), after=["steam/mechanical_press"],
              icon="create:sticky_mechanical_piston",
              text=["Problem: the anvil has to go up again after every blow, and a new block has to slide in under it.",
                    "With pistons: push the anvil sideways over an open shaft, let it fall, and lift it back with a "
                    "second "
                    "piston under the landing place. With a turtle: it digs the anvil with a pickaxe, places it "
                    "higher up "
                    "and lets it drop. With Create: a deployer places the block, and a funnel collects the plates.",
                    "An anvil that falls gets damaged now and then and breaks in the end. Keep a chest of spares in "
                    "the loop, "
                    "or the line stops one night without telling you. Tick this quest when 64 plates came out by "
                    "themselves."],
              choice=[reward("minecraft:anvil", 2), reward("create:brass_funnel", 4),
                      reward("minecraft:sticky_piston", 8)]),

    # The clamp kiln
    quest("kiln", "The Clamp Kiln", 6.25, -0.5, [item("minecraft:campfire", 4), item("odd:unfired_coke_bricks", 4)],
          after=["lychee"], subtitle="Smoke, not fire",
          text=["No furnace bakes the bricks of a coke oven. Craft unfired coke bricks from compressed coke clay, "
                "put them "
                "down as blocks and light a campfire under them. The smoke bakes each block after a while, often "
                "about a "
                "minute.",
                "Smoke passes through two layers of bricks and no more. A kiln therefore grows wide and never high: "
                "a row "
                "of ten campfires with twenty bricks above it works as well as it looks."]),
    gate("coke_bricks", "Coke Oven Bricks", 7.75, -3, item("gtceu:coke_oven_bricks", 26), after=["kiln"],
         text=["A coke oven takes 25 blocks of bricks, and its controller takes four more. This is your first real "
               "batch, "
               "so lay it out as a wide floor of campfires and bake it in one go.",
               "Rain puts no campfire out, but water does. Do not stand on them either."]),
    quest("firebricks", "Firebricks", 7.75, 0, item("gtceu:firebricks", 32), after=["kiln", "plate_anvil"],
          text=["Fireclay is brick dust and clay dust. A compressor presses it, four pieces make an unfired block, "
                "and the "
                "kiln bakes it.",
                "You need them for the primitive blast furnace now, and for much longer than that. Every batch of "
                "heating "
                "coils takes three blocks, and every batch of thermal machine cores takes more. Do not tear the kiln "
                "down."]),
    challenge("kiln_line", "A Kiln That Runs Itself", 11.25, 1.25, [check(), item("gtceu:firebricks", 64)],
              after=["miniature/turtle"], icon="odd:unfired_firebricks",
              text=["Problem: each brick is ready at its own time. Somebody has to look, take out the baked ones, "
                    "leave the "
                    "raw ones and fill the gaps.",
                    "With a turtle: give it a pickaxe, put it at the end of the row, one block above the bricks, with "
                    "supplies on top of it and a chest below it. Type tend fire 8 for a row of eight, or tend coke 8.",
                    "With Create: a row of deployers places the bricks, and drills on a slow gantry take them away. "
                    "Drills "
                    "cannot tell raw from baked, so let the gantry run only every few minutes. A block that breaks "
                    "too early "
                    "drops as an unfired one, and a filter sends it back to the start.",
                    "Long rows beat fast ones. The baking time never changes, so only more campfires give more "
                    "bricks."]),
    quest("mud_clay", "Clay from Dirt", 7.75, -1.25,
          [item("minecraft:mud", 8), item("minecraft:clay_ball", 32)], after=["kiln"],
          optional=True,
          text=["Smoke also dries mud into clay. Dirt in a barrel of water becomes mud, and a dry block of clay "
                "breaks into "
                "four balls.",
                "The sieve gives clay too, but not at the rate that a firebrick line eats it. A second row of "
                "campfires with "
                "the program tend clay solves this for good."]),
]

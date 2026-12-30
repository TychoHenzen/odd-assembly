from quest_data import challenge, check, gate, item, quest, reward

QUESTS = [
    # Vacuum tubes
    gate("tubes", "Vacuum Tubes", 3.25, 10.75, item("gtceu:vacuum_tube", 8),
         after=["steam/saw_deployer", "steam/steel", "steam/alloy"],
         subtitle="The first line you cannot skip",
         text=["Every electronic circuit takes two vacuum tubes, and only a line of deployers makes them.",
               "Start with a glass tube. One deployer adds a steel bolt, two deployers add a copper wire each, and a press "
               "closes the tube. Each glass tube gives two vacuum tubes.",
               "You can do it with one deployer and your own hands on a depot. A single LV machine takes about four "
               "tubes, though, and there are many of them ahead."]),
    challenge("tube_line", "Tubes by the Hundred", 3.25, 12.25, [check(), item("gtceu:vacuum_tube", 64)],
          after=["tubes"],
              icon="create:deployer",
              text=["Problem: three deployers and a press share one belt, and a part must never pass a deployer whose hand is "
                    "empty.",
                    "Lay out: glass tube, bolt, wire, wire, press. Feed each deployer from its own drawer with a chute or a "
                    "funnel. The belt stops on its own while a deployer waits, so an empty drawer pauses the line and "
                    "spoils nothing.",
                    "The mechanisms of robot arms use the same line with other parts. Put filters on the deployers "
                    "and a switch before the belt, and one line can do both jobs in turns."],
              choice=[reward("create:deployer", 2), reward("create:brass_funnel", 4), reward("gtceu:vacuum_tube", 16)]),

    # Silicon
    gate("soil", "Two Blocks of Soil", 0.75, -2, item("allthecompressed:dirt_2x", 2), after=["mv/aluminium"],
         text=["A crystal bed rests on two blocks of 81 dirt each. Your island holds 55 dirt and 26 grass blocks that "
               "drop dirt when you dig them up, which is 81 in all and one block. Only a barrel makes more: fill it "
               "with leaves, saplings or flowers and it composts into dirt. Compress nine dirt into a block, nine of "
               "those into the next.",
               "To automate it, feed a barrel from a hopper under a sapling farm, and take the dirt out below. A "
               "turtle that drops leaves into a barrel and picks up the dirt does the same. A bed takes two blocks, "
               "so a dozen beds take two thousand dirt."]),
    gate("crystal_bed", "Something to Grow On", 0.75, -0.25, item("odd:crystal_bed", 4), after=["mv/aluminium", "soil"],
         text=["Chips are cut from silicon boules, and a boule grows on a seed crystal. The seeds come from a crystal bed: "
               "an assembler presses clay, silicon and quartzite dust and two blocks of soil into it.",
               "Put the bed below a stalactite: a block of water, a stone block under it, pointed dripstone under that, and "
               "the bed at least two blocks below the tip. Then wait."]),
    quest("seeds", "Silicon Seeds", 0.75, 1.25, item("odd:silicon_seed", 8), after=["crystal_bed"],
          subtitle="Drip. Drip.",
          text=["Now and then a drop falls and the bed grows a cluster of crystals. Mine the cluster for two silicon seeds. "
                "The bed drops as well, so you can put it down again.",
                "It takes minutes for each drop, and no machine makes it faster. Only a longer row of stalactites gives more "
                "seeds. A boule takes eight seeds and makes sixteen wafers, so start with a dozen beds."]),
    challenge("crystal_farm", "The Crystal Cave", 1.25, 2.75, [check(), item("odd:silicon_seed", 16)],
              after=["seeds", "miniature/chunky"], icon="minecraft:pointed_dripstone",
              text=["Problem: the clusters finish at random, and a cluster that nobody mines catches no more drops.",
                    "With a turtle: a row of beds is the same job as a row of bricks. Leave two free blocks between the "
                    "beds and the tips, because the turtle walks through one of them. Give it a pickaxe and type tend "
                    "crystals 8.",
                    "With Create: a drill or a deployer with a pickaxe on a slow contraption mines the row, and deployers "
                    "put the beds back.",
                    "Failure: drops only fall while the chunk is loaded. The chunk controller is worth more here than "
                    "anywhere else, because this farm earns while you sleep."]),
    quest("boule", "The Boule", 0, 3.25, [item("gtceu:silicon_boule"), item("gtceu:silicon_wafer", 16)],
          after=["seeds", "lv/ebf", "miniature/core_stock", "mv/good_circuit", "mv/mv_pump", "mv/electrolyzer"],
          text="The electric blast furnace pulls 32 silicon dust, eight seeds and electrolyzed silicon into a boule. "
               "It takes seven and a half minutes at MV power. A cutter with water slices it into sixteen wafers."),
]

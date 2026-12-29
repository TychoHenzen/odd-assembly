from quest_data import challenge, check, gate, item, quest, reward, route

TITLE = "Crystals, Light and Chips"
ICON = "odd:developed_wafer"
GROUP = "odd"
DIRECTION = "down"  # this chapter reads from top to bottom, and the others from left to right

QUESTS = [
    # Vacuum tubes
    gate("tubes", "Vacuum Tubes", 4.5, 14, item("gtceu:vacuum_tube", 8),
         after=["steam/saw_deployer", "steam/steel", "steam/alloy"],
         subtitle="The first line you cannot skip",
         text=["Every electronic circuit takes two vacuum tubes, and only a line of deployers makes them.",
               "Start with a glass tube. One deployer adds a steel bolt, two deployers add a copper wire each, and a press "
               "closes the tube. Each glass tube gives two vacuum tubes.",
               "You can do it with one deployer and your own hands on a depot. A single LV machine takes about four "
               "tubes, though, and there are many of them ahead."]),
    challenge("tube_line", "Tubes by the Hundred", 4.5, 16, [check(), item("gtceu:vacuum_tube", 64)], after=["tubes"],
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
    gate("soil", "Two Blocks of Soil", 1.5, -2, item("allthecompressed:dirt_2x", 2), after=["mv/aluminium"],
         text=["A crystal bed rests on two blocks of 81 dirt each. Your island holds 55 dirt and 26 grass blocks that "
               "drop dirt when you dig them up, which is 81 in all and one block. Only a barrel makes more: fill it "
               "with leaves, saplings or flowers and it composts into dirt. Compress nine dirt into a block, nine of "
               "those into the next.",
               "To automate it, feed a barrel from a hopper under a sapling farm, and take the dirt out below. A "
               "turtle that drops leaves into a barrel and picks up the dirt does the same. A bed takes two blocks, "
               "so a dozen beds take two thousand dirt."]),
    gate("crystal_bed", "Something to Grow On", 1.5, 0.25, item("odd:crystal_bed", 4), after=["mv/aluminium", "soil"],
         text=["Chips are cut from silicon boules, and a boule grows on a seed crystal. The seeds come from a crystal bed: "
               "an assembler presses clay, silicon and quartzite dust and two blocks of soil into it.",
               "Put the bed below a stalactite: a block of water, a stone block under it, pointed dripstone under that, and "
               "the bed at least two blocks below the tip. Then wait."]),
    quest("seeds", "Silicon Seeds", 1.5, 2, item("odd:silicon_seed", 8), after=["crystal_bed"],
          subtitle="Drip. Drip.",
          text=["Now and then a drop falls and the bed grows a cluster of crystals. Mine the cluster for two silicon seeds. "
                "The bed drops as well, so you can put it down again.",
                "It takes minutes for each drop, and no machine makes it faster. Only a longer row of stalactites gives more "
                "seeds. A boule takes eight seeds and makes sixteen wafers, so start with a dozen beds."]),
    challenge("crystal_farm", "The Crystal Cave", 3, 4, [check(), item("odd:silicon_seed", 16)],
              after=["seeds", "miniature/chunky"], icon="minecraft:pointed_dripstone",
              text=["Problem: the clusters finish at random, and a cluster that nobody mines catches no more drops.",
                    "With a turtle: a row of beds is the same job as a row of bricks. Leave two free blocks between the "
                    "beds and the tips, because the turtle walks through one of them. Give it a pickaxe and type tend "
                    "crystals 8.",
                    "With Create: a drill or a deployer with a pickaxe on a slow contraption mines the row, and deployers "
                    "put the beds back.",
                    "Failure: drops only fall while the chunk is loaded. The chunk controller is worth more here than "
                    "anywhere else, because this farm earns while you sleep."]),
    quest("boule", "The Boule", 0.75, 4, [item("gtceu:silicon_boule"), item("gtceu:silicon_wafer", 16)],
          after=["seeds", "lv/ebf", "miniature/core_stock", "mv/good_circuit", "mv/mv_pump", "mv/electrolyzer"],
          text="The electric blast furnace pulls 32 silicon dust, eight seeds and electrolyzed silicon into a boule. "
               "It takes seven and a half minutes at MV power. A cutter with water slices it into sixteen wafers."),

    # Light
    quest("photoresist", "Photoresist", 1.5, 8, item("odd:photoresist_bucket"), after=["steam/latex", "mv/aluminium"],
          text=["Latex with silver dust in it reacts to light. Mix it in a GregTech mixer, or in a basin under a Create "
                "mixer. One bucket coats eight wafers.",
                "Your latex now goes into boards, cables, rubber and chips. If the tree taps cannot keep up, plant "
                "more jungle trees before you go on."]),
    route("coat_pool", "Dip Them", 4.5, 10, item("odd:resist_wafer", 8), after=["photoresist", "boule"],
          text="A pool of photoresist coats a wafer in three seconds. The pool from your circuit boards does it with "
               "another bucket: type dip wafers. It is quick to build, and the pool still empties by chance."),
    route("coat_spout", "Pour It On", 0, 10, [item("create:spout"), item("odd:resist_wafer", 8)], after=["photoresist", "boule"],
          text="A spout over a belt coats a wafer with exactly an eighth of a bucket and never wastes a drop. It needs "
               "pipes, a pump and rotation, and it fits into a line that already runs on belts."),
    gate("develop", "Developed Wafers", 0.75, 12, item("odd:developed_wafer", 8), after=["coat_pool", "coat_spout"], any_of=True,
         subtitle="Let there be light",
         text=["Throw coated wafers into clear water under strong light. Five seconds later the picture is there. The light "
               "level in the water has to be 12 or more.",
               "The sun does it for free, and stops in the evening. Glowstone or lamps around the pool work at all hours. "
               "In the dark a wafer just lies there. It does not spoil, and it does not tell you what is wrong either.",
               "A laser engraver takes nothing but developed wafers for its MV chips."]),
    challenge("litho_line", "Lithography", 0, 14, [check(), item("odd:developed_wafer", 32)], after=["develop"],
              icon="minecraft:glowstone",
              text=["Problem: coating and developing both happen in a pool, one wafer at a time, and wet and dry wafers look "
                    "the same to a hopper.",
                    "Let a stream help you. Wafers that drift through lit water for five seconds arrive finished. Water "
                    "flows eight blocks, so a bend or a second stream gives them the time. Only the end needs a hopper, "
                    "and a filter there sends the slow ones around again.",
                    "Or give each step its own pool: a turtle dips, drops into the second pool, waits and collects. This is "
                    "a program of a few lines, and dip.lua shows how to start.",
                    "Failure: one torch that burns down or one lamp without power, and the whole line fills with grey "
                    "wafers. Build a filter that can sound an alarm."],
              choice=[reward("minecraft:glowstone", 16), reward("create:spout", 1), reward("odd:photoresist_bucket", 2)]),
    gate("engraver", "Laser Engraver", 2.25, 14, item("gtceu:mv_laser_engraver"),
         after=["develop", "mv/mv_emitter", "mv/plunger", "mv/etched_rod"],
         text=["The engraver burns a circuit into a developed wafer through a coloured lens. The lens is not used up. "
               "It takes an electric piston, and a piston takes a forged plunger from a smithing table and an "
               "etched rod from an alchemy array.",
               "Ground gems make the first lenses. Ruby from crushed granite is red, emerald from gravel with an iron mesh is "
               "green, sapphire from crushed diorite is blue and a diamond is light blue."]),
    quest("chips", "Your First Chips", 2.25, 16, [item("gtceu:ilc_chip", 8), item("gtceu:ram_chip", 4)], after=["engraver"],
          text=["The red lens makes integrated logic circuits, and the green one makes memory. Cut the engraved wafer in a "
                "cutter for the chips.",
                "Follow one of them back: silicon, a drip in a cave, a furnace, tree sap with silver, sunlight in water "
                "and a laser with two runes in it. This is the most expensive square centimetre on your island."]),

    # Junctions
    gate("junction", "Doped Junctions", 3.75, 2, item("odd:doped_junction", 4),
         after=["lv/diode_ores", "botania/mana_pool", "botania/endoflame", "botania/wand"],
         text=["A diode is a crystal that lets current through one way, and mana is very good at telling a crystal what to do. "
               "Throw a small pile of gallium arsenide dust into a mana pool. It takes 4000 mana and gives four "
               "junctions, so mana makes the rare gallium go four times as far.",
               "A silicon wafer makes diodes without any mana, and the Diodes quest says how. The junction is the way "
               "to start when you have only a little gallium."]),
    quest("diodes", "Diodes", 4.5, 4, item("gtceu:diode", 8), after=["junction"],
          text=["One junction makes one diode with copper wire and glass, two if either the wire is annealed copper "
                "or the glass is polyethylene, and four if both are. The assembler takes all of these. The better "
                "recipe costs you a chemical reactor and saves three quarters of the gallium, which is the rarest "
                "thing in here.",
                "A plain silicon wafer needs no gallium and no mana. Put it in the assembler with four fine copper "
                "wires and polyethylene for two diodes, or with four fine annealed copper wires for four. The wafer "
                "is the cheaper route once you can make silicon."]),
    challenge("junction_line", "Mana on Tap", 4.5, 6, [check(), item("odd:doped_junction", 32)],
              after=["diodes"],
              icon="botania:mana_pool",
              text=["Problem: a pool hands out mana to anything that falls in, and takes in only what your flowers make.",
                    "A dropper over the pool and a hopper below it are enough for the items, because the pool changes them at "
                    "once. Hold the dropper with a comparator, which reads how full the pool is.",
                    "Work out the flow. Thirty-two junctions are eight piles and take 32000 mana, and a rune takes 5200 "
                    "for each craft. One pair of endoflames is no longer enough for both."]),
]

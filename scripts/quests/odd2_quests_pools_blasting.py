from quest_data import challenge, check, gate, item, quest, reward, route

QUESTS = [
    # Pools
    gate("pools", "Pools", 6.75, 5.5, item("gtceu:resin_circuit_board", 4),
         after=["steam/latex", "diamonds", "steam/macerator"],
         subtitle="Everything starts by getting wet",
         text=["Pour a bucket of latex into a hole and throw wood plates in. Each plate soaks for two seconds and "
               "comes out "
               "as a resin circuit board. Every electronic circuit of LV starts here, and nothing else makes the "
               "board.",
               "The plates soak one after the other. Now and then one of them takes the last of the latex with it, "
               "and the "
               "pool is empty. A bucket lasts for about eight boards.",
               "Dig the hole one block deep, with a solid floor. Items sink, and they do not come back from a deep "
               "one."]),
    route("cable_pool", "Dipped Cables", 9.75, 7.75, item("gtceu:tin_single_cable", 16), after=["pools", "steam/alloy"],
          text=["Bare tin, copper and red alloy wire comes out of latex as finished cable. A bucket covers about "
                "three wires.",
                "It needs no sulfur, no press and no power. The price is latex, because the same bucket makes more "
                "rubber "
                "if you process it."]),
    route("cable_rubber", "Pressed Cables", 9.75, 9,
          [item("gtceu:rubber_plate", 16), item("gtceu:tin_single_cable", 16)],
          after=["steam/rubber"],
          text=["The usual way: a wire and a rubber plate make a cable. An extractor and an alloy smelter get more "
                "rubber "
                "out of the same latex.",
                "It takes three machines and sulfur. This is the better way for thick cables, "
                "which no pool can make."]),
    quest("cables", "Wired Up", 11.25, 8.5, item("gtceu:red_alloy_single_cable", 8),
          after=["cable_pool", "cable_rubber"], any_of=True,
          text="Either way works, and most factories end up with both: a pool for the thin cables and rubber for "
               "everything "
               "else. Red alloy cable goes into the computers of your machines."),
    challenge("pool_line", "Keep the Pool Full", 8.25, 4.25, [check(), item("gtceu:resin_circuit_board", 32)],
              after=["pools", "miniature/turtle"], icon="odd:latex_bucket",
              text=["Problem: nobody knows which board empties the pool. A line that pours on a timer wastes latex "
                    "or runs "
                    "dry.",
                    "With a turtle: put it in front of the hole, with supplies and full buckets above it and a chest "
                    "below "
                    "it. Type dip boards, dip tin, dip copper, dip red_alloy, dip wood or dip wafers. It looks at "
                    "the pool "
                    "before each dip.",
                    "With Create: a pump that ends in an open pipe pours a new pool as soon as the hole is empty. "
                    "Drop the "
                    "plates in slowly, and collect them with something that has a filter, because a plain hopper "
                    "swallows dry plates as well as wet ones.",
                    "Build it with room to grow. The same pool design comes back for creosote, for hot metal and for "
                    "the "
                    "photoresist of your first chips."],
              choice=[reward("odd:latex_bucket", 4), reward("create:mechanical_pump", 2),
                      reward("minecraft:hopper", 8)]),
    quest("treated_wood", "Pickled Planks", 8.25, 5.5, item("gtceu:treated_wood_planks", 16),
          after=["pools", "steam/coke_oven"], optional=True,
          text="A pool of creosote turns any planks into treated wood. The coke oven makes more creosote than you "
               "will ever "
               "burn, so this is a good use for it."),

    # Blasts
    quest("diamonds", "Industrial Diamonds", 5.25, 3.25, [item("minecraft:diamond", 4), item("gtceu:powderbarrel")],
          after=["plate_anvil"], subtitle="Stand back",
          text=["An explosion turns coal blocks into diamonds. Two coal blocks give one diamond, and one blast gives "
                "at "
                "most four.",
                "Dig a hole of one block and put obsidian on its other five sides. Put a powderbarrel into the hole, "
                "click it with a flint and steel, throw eight coal blocks in and run. TNT works as well."]),
    gate("clad", "Explosion-Clad Steel", 9.75, 4.25, item("odd:clad_steel", 12), after=["mv/aluminium"],
         text=["No furnace joins aluminium and steel, but a blast welds them. One block of each gives three blocks "
               "of clad "
               "steel, and one blast welds at most four pairs.",
               "Every field that builds forge cores or thermal cores takes ten blocks for its lid and its floor. So "
               "a blast "
               "of twelve is just enough for four benders, lathes or furnaces.",
               "Throw in exactly four blocks of each metal. The blast destroys everything above that."]),
    quest("diamond_turtle", "Automate the Diamonds", 7.75, 2.75, item("computercraft:turtle_advanced"),
          after=["diamonds", "miniature/turtle"],
          text=["Use an advanced turtle, because a blast destroys a normal one. Put it in front of the open side of "
                "the "
                "hole, facing it, and put one chest behind the turtle. Leave the other sides of the turtle free, "
                "because the blast reaches a little around it.",
                "Put a flint and steel, coal blocks and powderbarrels into the chest. Open the turtle and type "
                "blast diamonds, or blast diamonds 10 to stop after ten blasts. The diamonds go into the same chest."]),
    challenge("clad_line", "Blasting on Schedule", 11.25, 3.5, [check(), item("odd:clad_steel", 32)],
              after=["clad", "diamond_turtle"], icon="gtceu:powderbarrel",
              text=["Problem: the blast wants exact numbers. Too few blocks waste the powder, and too many waste the "
                    "metal.",
                    "With a turtle: the diamond blaster does this too. Fill its chest with aluminium blocks, steel "
                    "blocks "
                    "and powderbarrels and type blast clad.",
                    "Without one: a dropper that holds four and four, a deployer with the flint and steel, and a water "
                    "curtain that carries the blocks out after the smoke is gone.",
                    "The powder is the slow part. Gunpowder comes from the mob farm, so link the two before you order "
                    "twenty machines."]),
]

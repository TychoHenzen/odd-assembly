from quest_data import check, gate, item, quest

QUESTS = [
    quest("patterns", "Patterns", 5.15625, 5.37890625,
          [item("ae2:pattern_encoding_terminal"), item("ae2:blank_pattern", 8)],
          after=["terminal"],
          text=["A pattern tells the network how to make something. Look up a recipe and press the plus button to fill it "
                "into the pattern encoding terminal.",
                "Use a crafting pattern for a crafting table and a processing pattern for a machine. Leave programmed "
                "circuits and presses out of a processing pattern, because they stay in the machine."]),
    gate("facades", "Facades", 9.97265625, 5.37890625, item("ae2:facade", 4), after=["patterns"],
         text=["A facade is a thin cover that looks like a block. Put a block in the middle of a crafting grid "
               "and a cable anchor on each of its four sides, and you get four facades that wear that block's look.",
               "Every pattern provider takes one in the middle of its recipe, and a factory runs one provider for "
               "each machine it feeds, so you will make them by the dozen. A molecular assembler makes them "
               "without you: encode a crafting pattern with the block and the four anchors, and let a pattern "
               "provider next to the assembler hand them over.",
               "A facade clipped onto a cable hides the cable behind that block's look."]),
    quest("assembler", "Molecular Assembler", 8.00390625, 3.41015625,
          [item("ae2:pattern_provider"), item("ae2:molecular_assembler")],
          after=["patterns", "cpu", "facades", "mv/pyrolyse_liner"],
          text=["A molecular assembler next to a pattern provider makes everything that a crafting table can make.",
                "It cannot bake, dip, blast or shrink anything. For those crafts the network only sees a chest that fills up. "
                "Let an exporting bus stock their supply chests and a storage bus watch what comes out."]),
    quest("autocraft", "Autocraft with GregTech", 12.890625, 7.3125, item("ae2:pattern_provider", 4),
          after=["patterns", "cpu", "facades", "mv/pyrolyse_liner"],
          text=["Put a pattern provider against a GregTech machine, or against the input bus of a multiblock. It pushes "
                "the ingredients of its processing patterns in.",
                "The result has to come back into the network. Let the machine eject into the provider, or put an "
                "import bus or an interface on the output bus.",
                "Set the programmed circuit in the machine itself and give each circuit setting its own machine. "
                "GregTech's own ME buses arrive at EV."]),
    quest("table_provider", "Autocraft in the Big Table", 12.890625, 5.8125,
          item("applied_extended_crafting:table_advanced_pattern_provider"),
          after=["autocraft", "odd2/advanced_auto_table"],
          text="This provider contains an advanced auto table. Give it a processing pattern for the 5x5 recipe, and the "
               "network makes controllers and drives by itself."),
    quest("odd_stock", "Teach the Network Patience", 12.890625, 8.5625, [check(), item("ae2:level_emitter", 2)],
          after=["autocraft", "miniature/automate"], shape="hexagon", optional=True,
          text=["Problem: a field, a kiln or an altar answers no pattern. It makes things when it wants to, and an order that "
                "waits for it blocks a crafting CPU.",
                "One way is a stock. A level emitter switches the turtle on when frames run low, and orders only ever take "
                "from the shelf.",
                "The other way is a processing pattern that lies a little: the provider pushes the 27 blocks into the "
                "turtle's chest, and the cores come back through an interface. This works if one order never mixes with "
                "the next. Turn blocking mode on.",
                "Failure: a pool that eats an unknown amount of latex fits in no pattern. Keep its fluid outside of the "
                "order."]),
    quest("ex_provider", "Extended Pattern Provider", 9.640625, 7.3125, item("expatternprovider:ex_pattern_provider"),
          after=["autocraft", "hv/hv_hull"],
          text=["ExtendedAE's provider holds more patterns than the plain one, and it has more sides to push from. "
                "It takes a pattern provider, two capacity cards and an HV circuit.",
                "One of these on a machine with many recipes replaces a row of plain providers, so give it the machine "
                "that has the most circuit settings."]),
    quest("requester", "ME Requester", 14.140625, 7.3125, item("merequester:requester"),
          after=["autocraft"],
          text="The requester keeps an amount of something in stock. Tell it what you want and how many, and it orders "
               "more whenever the network runs low."),
    quest("bottleneck", "Find the Bottleneck", 14.140625, 8.5625, item("ae2netanalyser:network_analyser"),
          after=["autocraft"],
          text=["When an order is stuck, open the crafting status in a terminal. It shows how long each step takes and "
                "which one waits. The usual reasons are a machine without power, a full output or a wrong circuit.",
                "The order preview can also show the whole craft as a tree, so you see what is missing before you start.",
                "The network analyser shows the channels of a network in the world. A device without a channel does "
                "nothing."]),
]

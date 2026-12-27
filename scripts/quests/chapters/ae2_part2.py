from quest_data import check, gate, item, quest  # noqa: F401

QUESTS = [
    quest("terminal", "ME Terminal", 10, 3.75, [item("ae2:crafting_terminal"), item("ae2:storage_bus")],
          after=["controller", "drive"],
          text="Put the terminal on a cable to see everything in the network. A storage bus on your drawer controller or "
               "on an item vault adds what is in there, so nothing has to move."),
    quest("cell_16k", "16k Storage Cell", 15, 9.75, item("ae2:item_storage_cell_16k"),
          after=["cell_4k", "hv/hv_assembler"], hide_lines=True,
          text="An HV assembler makes the storage component from three 4k components, a calculation processor and "
               "an HV circuit. A 16k cell holds four times as much as a 4k one, and it is the largest cell that "
               "this tier makes."),
    quest("cpu", "Crafting CPU", 15, 12, [item("ae2:1k_crafting_storage"), item("ae2:crafting_accelerator")],
          after=["terminal", "cell_1k"],
          text="A crafting CPU is a solid box of crafting units with at least one crafting storage. It runs one order at a "
               "time. A co-processor lets it send out more steps at once."),
    quest("patterns", "Patterns", 12, 1.5, [item("ae2:pattern_encoding_terminal"), item("ae2:blank_pattern", 8)],
          after=["terminal"],
          text=["A pattern tells the network how to make something. Look up a recipe and press the plus button to fill it "
                "into the pattern encoding terminal.",
                "Use a crafting pattern for a crafting table and a processing pattern for a machine. Leave programmed "
                "circuits and presses out of a processing pattern, because they stay in the machine."]),
    gate("facades", "Facades", 18, 2.25, item("ae2:facade", 4), after=["patterns"],
         text=["A facade is a thin cover that looks like a block. Put a block in the middle of a crafting grid "
               "and a cable anchor on each of its four sides, and you get four facades that wear that block's look.",
               "Every pattern provider takes one in the middle of its recipe, and a factory runs one provider for "
               "each machine it feeds, so you will make them by the dozen. A molecular assembler makes them "
               "without you: encode a crafting pattern with the block and the four anchors, and let a pattern "
               "provider next to the assembler hand them over.",
               "A facade clipped onto a cable hides the cable behind that block's look."]),
    quest("assembler", "Molecular Assembler", 19, 3.75, [item("ae2:pattern_provider"), item("ae2:molecular_assembler")],
          after=["patterns", "cpu", "facades"],
          text=["A molecular assembler next to a pattern provider makes everything that a crafting table can make.",
                "It cannot bake, dip, blast or shrink anything. For those crafts the network only sees a chest that fills up. "
                "Let an exporting bus stock their supply chests and a storage bus watch what comes out."]),
    quest("autocraft", "Autocraft with GregTech", 24, -1.5, item("ae2:pattern_provider", 4),
          after=["patterns", "cpu", "facades"],
          text=["Put a pattern provider against a GregTech machine, or against the input bus of a multiblock. It pushes "
                "the ingredients of its processing patterns in.",
                "The result has to come back into the network. Let the machine eject into the provider, or put an "
                "import bus or an interface on the output bus.",
                "Set the programmed circuit in the machine itself and give each circuit setting its own machine. "
                "GregTech's own ME buses arrive at EV."]),
    quest("table_provider", "Autocraft in the Big Table", 35, 6,
          item("applied_extended_crafting:table_advanced_pattern_provider"),
          after=["autocraft", "odd2/advanced_auto_table"],
          text="This provider contains an advanced auto table. Give it a processing pattern for the 5x5 recipe, and the "
               "network makes controllers and drives by itself."),
    quest("odd_stock", "Teach the Network Patience", 33, 11.25, [check(), item("ae2:level_emitter", 2)],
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
    quest("ex_provider", "Extended Pattern Provider", 26, -1.5, item("expatternprovider:ex_pattern_provider"),
          after=["autocraft", "hv/hv_hull"],
          text=["ExtendedAE's provider holds more patterns than the plain one, and it has more sides to push from. "
                "It takes a pattern provider, two capacity cards and an HV circuit.",
                "One of these on a machine with many recipes replaces a row of plain providers, so give it the machine "
                "that has the most circuit settings."]),
    quest("requester", "ME Requester", 25, 10.5, item("merequester:requester"),
          after=["autocraft"],
          text="The requester keeps an amount of something in stock. Tell it what you want and how many, and it orders "
               "more whenever the network runs low."),
    quest("bottleneck", "Find the Bottleneck", 25, 2.25, item("ae2netanalyser:network_analyser"),
          after=["autocraft"],
          text=["When an order is stuck, open the crafting status in a terminal. It shows how long each step takes and "
                "which one waits. The usual reasons are a machine without power, a full output or a wrong circuit.",
                "The order preview can also show the whole craft as a tree, so you see what is missing before you start.",
                "The network analyser shows the channels of a network in the world. A device without a channel does "
                "nothing."]),
]

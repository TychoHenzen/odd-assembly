from quest_data import check, gate, item, quest

TITLE = "6. ME Network"
ICON = "ae2:controller"
GROUP = "milestone1"

QUESTS = [
    quest("certus", "Certus Quartz", 0, 4.5, item("gtceu:certus_quartz_gem", 32),
          after=["mv/mv_hull"],
          text=["Applied Energistics 2 stores everything you own in one network and crafts for you. Certus quartz "
                "is its main material.",
                "Crushed diorite gives raw certus quartz with an iron mesh or better. A furnace turns each raw piece "
                "into two gems."]),
    quest("charged", "Charged by Lightning", 2, 3.75, item("ae2:charged_certus_quartz_crystal", 16),
          after=["certus", "odd2/magnetic"],
          text=["Lightning charges certus quartz. Put a lightning rod under the open sky, wait for a thunderstorm and "
                "throw 16 gems on the ground right next to the rod.",
                "One strike charges at most 16 gems and destroys all the others, so never throw more. Stay some blocks "
                "away, because lightning hurts and starts fires. Build the place out of stone.",
                "Every field of logic cores takes one crystal as well, so your first MV assembler waits for a storm. "
                "At HV a polarizer does this without one."]),
    quest("charged_turtle", "Automate the Lightning", 4, 1.5, [item("minecraft:lightning_rod"), item("computercraft:turtle_normal")],
          after=["charged", "miniature/turtle"],
          text=["Put the rod in front of a turtle, on the same height. Put stone below the rod and on its other three "
                "sides. Put a chest behind the turtle.",
                "One block higher, the space above the rod and the turtle stays open to the sky. Put glass all around "
                "these two spaces, also on top of the chest, so that no crystal rolls away.",
                "Put certus quartz gems and some coal into the chest, open the turtle and type strike certus. It lays out 16 gems, picks them "
                "up again after 20 seconds, and puts the charged ones into the same chest. It works through every storm "
                "as long as its chunk is loaded, so give it a chunk controller."]),
    gate("fluix", "Fluix Crystals", 6, 3.75, item("ae2:fluix_crystal", 16),
         after=["charged"],
         text=["Throw a charged certus crystal, a piece of redstone dust and a nether quartz into water. They turn into "
               "two fluix crystals. Nothing else makes fluix, because Create's mixer and the reaction chamber of "
               "Advanced AE no longer do.",
               "To automate it, put a turtle over one block of water with a glass rim, and a chest with the three "
               "items in equal numbers on top of the turtle. Type soak, and it drops them in together. A hopper "
               "below the water collects the crystals into a chest. A controller, a drive and every core of a "
               "provider or an interface take fluix, so the network asks for dozens."]),
    quest("sky_stone", "Sky Stone", 6, 0, [item("ae2:sky_dust", 8), item("ae2:sky_stone_block", 8)],
          after=["mv/good_circuit", "mv/mv_pump", "miniature/core_stock"],
          text="No meteorites fall into the void. An MV mixer makes sky stone dust from stone dust, ender pearl dust and "
               "glowstone dust, and a compressor turns it into sky stone. A furnace no longer smooths it, but an "
               "entropy manipulator does."),
    gate("smooth_sky_stone", "Smooth Sky Stone", 8, 3.75, item("ae2:smooth_sky_stone_block", 12),
         after=["sky_stone", "fluix", "processors"],
         text=["Craft an entropy manipulator from a fluix crystal, an energy cell, an engineering processor, two iron "
               "ingots and a crafting table. Charge it in a charger, put a block of sky stone down and heat it with a "
               "right click. Mine the block again for smooth sky stone. A controller takes twelve of them.",
               "To automate it, type heat on a turtle with a pickaxe. Put the manipulator and the sky stone into the "
               "chest on top of it. The turtle places a block, heats it, mines it and puts the smooth block back. "
               "A manipulator holds about a hundred and thirty uses, so put it into a charger when its bar runs "
               "low."]),
    quest("presses", "Processor Presses", 4, 6,
          [item("gtceu:mv_forming_press"), item("ae2:silicon_press"), item("ae2:logic_processor_press"),
           item("ae2:engineering_processor_press"), item("ae2:calculation_processor_press")],
          after=["miniature/kanthal"],
          text=["There is no inscriber here. An MV forming press makes four presses, and you need each of them once. A "
                "press is four steel plates and one plate of silicon, gold, diamond or certus quartz.",
                "The same machine then prints with them. The press stays in its slot, so one forming press for each kind "
                "of print can run forever."]),
    gate("salt", "Salt Crust", 2, 6.75, item("odd:salt_crust", 16), after=["island/barrel"],
         text=["Every processor takes a crust of salt as flux for its solder. Fill a barrel with sea water, which is "
               "water with sand dropped into it, and pour lava on top. The barrel sets into a crust of salt, and "
               "nothing else makes one.",
               "To automate it, run a pipe of water through a second barrel with sand to get the sea water, and pour "
               "it into a barrel from above, then pour in lava from a crucible line. A hopper below takes the crust "
               "out. A processor line uses a crust for each processor."]),
    gate("charged_redstone", "Charged Redstone", 4, 7.75, item("appflux:charged_redstone", 16),
         after=["mv/mv_hull"],
         text=["Every processor takes a piece of charged redstone as its filling. Put a redstone dust into a charger, "
               "which takes power from the network or from a crank that you turn by hand, and take the charged one out "
               "again. Nothing else charges redstone, because the reaction chamber that did is gone.",
               "To automate it, put a hopper above the charger with redstone dust in a chest on top of it, and a hopper "
               "below the charger over a second chest. Put an energy acceptor against the charger and a GregTech cable "
               "on the acceptor. A processor line takes one piece for each processor."]),
    quest("processors", "Processors", 6, 6.75,
          [item("ae2:logic_processor", 4), item("ae2:engineering_processor", 4), item("ae2:calculation_processor", 4)],
          after=["presses", "salt", "charged_redstone"],
          text=["Print gold, diamond and certus quartz plates in the forming press. The silicon print goes on a developed wafer "
                "from your lithography. An MV assembler then joins a print, a printed silicon, a piece of charged redstone and "
                "a crust of salt with some liquid soldering alloy.",
                "Your first network takes well over a hundred of them. This is the order that your crystal farm and your light "
                "pool were built for, and it shows at once whether they are large enough.",
                "Every part of the network takes processors, so give them their own small line of machines."]),
    quest("controller", "ME Controller", 10, 2.25, item("ae2:controller"),
          after=["smooth_sky_stone", "odd2/advanced_table"],
          text=["The controller is the heart of the network. It is made in the advanced crafting table and takes smooth "
                "sky stone, fluix, engineering processors, MV circuits and an MV machine hull.",
                "You will want more than one, because each side of a controller block carries 32 channels. Put an "
                "advanced auto table under a chest to make them."]),
    quest("drive", "ME Drive", 10, 6, item("ae2:drive"),
          after=["smooth_sky_stone", "odd2/advanced_table"],
          text="The drive holds ten storage cells. It is made in the advanced crafting table as well."),
    quest("power", "Power the Network", 12, 1.5, item("ae2:energy_acceptor"),
          after=["controller"],
          text="Put the energy acceptor next to the controller and connect a GregTech cable to it. The network makes no "
               "power of its own here, and an acceptor on the network does not take power back out."),
    quest("cell_1k", "1k Storage Cell", 12, 9.75, item("ae2:item_storage_cell_1k"),
          after=["drive"],
          text="An MV assembler makes the storage component. Each cell holds up to 63 kinds of items, so use cells for "
               "many different things and drawers for large amounts of one thing."),
    quest("cell_4k", "4k Storage Cell", 14, 9.75, item("ae2:item_storage_cell_4k"),
          after=["cell_1k"],
          text="Three 1k components make one 4k component. Larger cells come with the next tiers: 16k at HV, 64k at EV "
               "and 256k at IV."),
    quest("terminal", "ME Terminal", 12, 3.75, [item("ae2:crafting_terminal"), item("ae2:storage_bus")],
          after=["controller", "drive"],
          text="Put the terminal on a cable to see everything in the network. A storage bus on your drawer controller or "
               "on an item vault adds what is in there, so nothing has to move."),
    quest("cell_16k", "16k Storage Cell", 17, 9.75, item("ae2:item_storage_cell_16k"),
          after=["cell_4k", "hv/hv_assembler"], hide_lines=True,
          text="An HV assembler makes the storage component from three 4k components, a calculation processor and "
               "an HV circuit. A 16k cell holds four times as much as a 4k one, and it is the largest cell that "
               "this tier makes."),
    quest("cpu", "Crafting CPU", 17, 12, [item("ae2:1k_crafting_storage"), item("ae2:crafting_accelerator")],
          after=["terminal", "cell_1k"],
          text="A crafting CPU is a solid box of crafting units with at least one crafting storage. It runs one order at a "
               "time. A co-processor lets it send out more steps at once."),
    quest("patterns", "Patterns", 14, 1.5, [item("ae2:pattern_encoding_terminal"), item("ae2:blank_pattern", 8)],
          after=["terminal"],
          text=["A pattern tells the network how to make something. Look up a recipe and press the plus button to fill it "
                "into the pattern encoding terminal.",
                "Use a crafting pattern for a crafting table and a processing pattern for a machine. Leave programmed "
                "circuits and presses out of a processing pattern, because they stay in the machine."]),
    gate("facades", "Facades", 20, 2.25, item("ae2:facade", 4), after=["patterns"],
         text=["A facade is a thin cover that looks like a block. Put a block in the middle of a crafting grid "
               "and a cable anchor on each of its four sides, and you get four facades that wear that block's look.",
               "Every pattern provider takes one in the middle of its recipe, and a factory runs one provider for "
               "each machine it feeds, so you will make them by the dozen. A molecular assembler makes them "
               "without you: encode a crafting pattern with the block and the four anchors, and let a pattern "
               "provider next to the assembler hand them over.",
               "A facade clipped onto a cable hides the cable behind that block's look."]),
    quest("assembler", "Molecular Assembler", 21, 3.75, [item("ae2:pattern_provider"), item("ae2:molecular_assembler")],
          after=["patterns", "cpu", "facades"],
          text=["A molecular assembler next to a pattern provider makes everything that a crafting table can make.",
                "It cannot bake, dip, blast or shrink anything. For those crafts the network only sees a chest that fills up. "
                "Let an exporting bus stock their supply chests and a storage bus watch what comes out."]),
    quest("autocraft", "Autocraft with GregTech", 26, -1.5, item("ae2:pattern_provider", 4),
          after=["patterns", "cpu", "facades"],
          text=["Put a pattern provider against a GregTech machine, or against the input bus of a multiblock. It pushes "
                "the ingredients of its processing patterns in.",
                "The result has to come back into the network. Let the machine eject into the provider, or put an "
                "import bus or an interface on the output bus.",
                "Set the programmed circuit in the machine itself and give each circuit setting its own machine. "
                "GregTech's own ME buses arrive at EV."]),
    quest("table_provider", "Autocraft in the Big Table", 37, 6,
          item("applied_extended_crafting:table_advanced_pattern_provider"),
          after=["autocraft", "odd2/advanced_auto_table"],
          text="This provider contains an advanced auto table. Give it a processing pattern for the 5x5 recipe, and the "
               "network makes controllers and drives by itself."),
    quest("odd_stock", "Teach the Network Patience", 35, 11.25, [check(), item("ae2:level_emitter", 2)],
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
    quest("ex_provider", "Extended Pattern Provider", 28, -1.5, item("expatternprovider:ex_pattern_provider"),
          after=["autocraft", "hv/hv_hull"],
          text=["ExtendedAE's provider holds more patterns than the plain one, and it has more sides to push from. "
                "It takes a pattern provider, two capacity cards and an HV circuit.",
                "One of these on a machine with many recipes replaces a row of plain providers, so give it the machine "
                "that has the most circuit settings."]),
    quest("requester", "ME Requester", 27, 10.5, item("merequester:requester"),
          after=["autocraft"],
          text="The requester keeps an amount of something in stock. Tell it what you want and how many, and it orders "
               "more whenever the network runs low."),
    quest("bottleneck", "Find the Bottleneck", 27, 2.25, item("ae2netanalyser:network_analyser"),
          after=["autocraft"],
          text=["When an order is stuck, open the crafting status in a terminal. It shows how long each step takes and "
                "which one waits. The usual reasons are a machine without power, a full output or a wrong circuit.",
                "The order preview can also show the whole craft as a tree, so you see what is missing before you start.",
                "The network analyser shows the channels of a network in the world. A device without a channel does "
                "nothing."]),
]

from quest_data import item, quest

QUESTS = [
    quest("processors", "Processors", 6, 6.75,
          [item("ae2:logic_processor", 4), item("ae2:engineering_processor", 4), item("ae2:calculation_processor", 4)],
          after=["presses", "salt", "charged_redstone"],
          text=["Print gold, diamond and certus quartz plates in the forming press. The silicon print goes on a "
                "developed wafer from your lithography. An MV assembler then joins a print, a printed silicon, "
                "a piece of charged redstone and "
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
]

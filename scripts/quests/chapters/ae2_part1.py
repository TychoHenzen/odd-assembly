from quest_data import check, gate, item, quest  # noqa: F401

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
    quest("fluix", "Fluix Crystals", 6, 3.75, item("ae2:fluix_crystal", 16),
          after=["charged"],
          text=["Throw a charged certus crystal, a piece of redstone dust and a nether quartz into water. They turn into "
                "two fluix crystals.",
                "A dropper over one block of water automates this. Put the three items into it in equal numbers, and let "
                "a hopper below the water collect the crystals through a filter."]),
    quest("sky_stone", "Sky Stone", 6, 0, [item("ae2:sky_dust", 8), item("ae2:sky_stone_block", 8)],
          after=["mv/good_circuit", "mv/mv_pump", "miniature/core_stock"],
          text="No meteorites fall into the void. An MV mixer makes sky stone dust from stone dust, ender pearl dust and "
               "glowstone dust, and a compressor turns it into sky stone. Smelt that for smooth sky stone."),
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
    quest("processors", "Processors", 6, 6.75,
          [item("ae2:logic_processor", 4), item("ae2:engineering_processor", 4), item("ae2:calculation_processor", 4)],
          after=["presses", "salt"],
          text=["Print gold, diamond and certus quartz plates in the forming press. The silicon print goes on a developed wafer "
                "from your lithography. An MV assembler then joins a print, a printed silicon, redstone dust and a crust of "
                "salt with some liquid soldering alloy.",
                "Your first network takes well over a hundred of them. This is the order that your crystal farm and your light "
                "pool were built for, and it shows at once whether they are large enough.",
                "Every part of the network takes processors, so give them their own small line of machines."]),
    quest("controller", "ME Controller", 8, 2.25, item("ae2:controller"),
          after=["processors", "fluix", "sky_stone", "odd2/advanced_table"],
          text=["The controller is the heart of the network. It is made in the advanced crafting table and takes smooth "
                "sky stone, fluix, engineering processors, MV circuits and an MV machine hull.",
                "You will want more than one, because each side of a controller block carries 32 channels. Put an "
                "advanced auto table under a chest to make them."]),
    quest("drive", "ME Drive", 8, 6, item("ae2:drive"),
          after=["processors", "fluix", "odd2/advanced_table"], hide_lines=True,
          text="The drive holds ten storage cells. It is made in the advanced crafting table as well."),
    quest("power", "Power the Network", 10, 1.5, item("ae2:energy_acceptor"),
          after=["controller"],
          text="Put the energy acceptor next to the controller and connect a GregTech cable to it. The network makes no "
               "power of its own here, and an acceptor on the network does not take power back out."),
    quest("cell_1k", "1k Storage Cell", 10, 9.75, item("ae2:item_storage_cell_1k"),
          after=["drive"],
          text="An MV assembler makes the storage component. Each cell holds up to 63 kinds of items, so use cells for "
               "many different things and drawers for large amounts of one thing."),
    quest("cell_4k", "4k Storage Cell", 12, 9.75, item("ae2:item_storage_cell_4k"),
          after=["cell_1k"],
          text="Three 1k components make one 4k component. Larger cells come with the next tiers: 16k at HV, 64k at EV "
               "and 256k at IV."),
]

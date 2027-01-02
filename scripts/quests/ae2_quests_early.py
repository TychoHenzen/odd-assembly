from quest_data import gate, item, quest

QUESTS = [
    quest("certus", "Certus Quartz", 0.25, 2.09375, item("gtceu:certus_quartz_gem", 32),
          after=["mv/mv_hull"],
          text=["Applied Energistics 2 stores everything you own in one network and crafts for you. Certus quartz "
                "is its main material.",
                "Crushed diorite gives raw certus quartz with an iron mesh or better. A furnace turns each raw piece "
                "into two gems."]),
    quest("charged", "Charged by Lightning", 1.5, 2.09375, item("ae2:charged_certus_quartz_crystal", 16),
          after=["certus", "odd2/magnetic"],
          text=["Lightning charges certus quartz. Put a lightning rod under the open sky, wait for a thunderstorm and "
                "throw 16 gems on the ground right next to the rod.",
                "One strike charges at most 16 gems and destroys all the others, so never throw more. Stay some blocks "
                "away, because lightning hurts and starts fires. Build the place out of stone.",
                "Every field of logic cores takes one crystal as well, so your first MV assembler waits for a storm. "
                "At HV a polarizer does this without one."]),
    quest("charged_turtle", "Automate the Lightning", 1.5, 0.84375,
          [item("minecraft:lightning_rod"), item("computercraft:turtle_normal")],
          after=["charged", "miniature/turtle"],
          text=["Put the rod in front of a turtle, on the same height. Put stone below the rod and on its other three "
                "sides. Put a chest behind the turtle.",
                "One block higher, the space above the rod and the turtle stays open to the sky. Put glass all around "
                "these two spaces, also on top of the chest, so that no crystal rolls away.",
                "Put certus quartz gems and some coal into the chest, open the turtle and type strike certus. It lays out 16 gems, picks them "
                "up again after 20 seconds, and puts the charged ones into the same chest. It works through every storm "
                "as long as its chunk is loaded, so give it a chunk controller."]),
    gate("fluix", "Fluix Crystals", 1.5, 3.59375, item("ae2:fluix_crystal", 16),
         after=["charged"],
         text=["Throw a charged certus crystal, a piece of redstone dust and a nether quartz into water. They turn into "
               "two fluix crystals. Nothing else makes fluix, because Create's mixer and the reaction chamber of "
               "Advanced AE no longer do.",
               "To automate it, put a turtle over one block of water in a pit of stone, and a chest with the three "
               "items in equal numbers on top of the turtle. Type soak, and it drops them in together, picks the "
               "crystals up and puts them into the chest. A controller, a drive and every core of a provider or an "
               "interface take fluix, so the network asks for dozens."]),
    quest("sky_stone", "Sky Stone", 0, 5.34375, [item("ae2:sky_dust", 8), item("ae2:sky_stone_block", 8)],
          after=["mv/good_circuit", "mv/mv_pump", "miniature/core_stock"],
          text="No meteorites fall into the void. An MV mixer makes sky stone dust from stone dust, ender pearl dust and "
               "glowstone dust, and a compressor turns it into sky stone. A furnace no longer smooths it, but an "
               "entropy manipulator does."),
    gate("smooth_sky_stone", "Smooth Sky Stone", 1.5, 5.34375, item("ae2:smooth_sky_stone_block", 12),
         after=["sky_stone", "fluix", "processors"],
         text=["Craft an entropy manipulator from a fluix crystal, an energy cell, an engineering processor, two iron "
               "ingots and a crafting table. Charge it in a charger, put a block of sky stone down and heat it with a "
               "right click. Mine the block again for smooth sky stone. A controller takes twelve of them.",
               "To automate it, type heat on a turtle with a pickaxe. Put the manipulator and the sky stone into the "
               "chest on top of it. The turtle places a block, heats it, mines it and puts the smooth block back. "
               "A manipulator holds about a hundred and thirty uses, so put it into a charger when its bar runs "
               "low."]),
    quest("presses", "Processor Presses", 0.25, 6.84375,
          [item("gtceu:mv_forming_press"), item("ae2:silicon_press"), item("ae2:logic_processor_press"),
           item("ae2:engineering_processor_press"), item("ae2:calculation_processor_press")],
          after=["miniature/kanthal"],
          text=["There is no inscriber here. An MV forming press makes four presses, and you need each of them once. A "
                "press is four steel plates and one plate of silicon, gold, diamond or certus quartz.",
                "The same machine then prints with them. The press stays in its slot, so one forming press for each kind "
                "of print can run forever."]),
    gate("salt", "Salt Crust", 1.5, 8.34375, item("odd:salt_crust", 16), after=["island/barrel"],
         text=["Every processor takes a crust of salt as flux for its solder. Fill a barrel with sea water, which is "
               "water with sand dropped into it, and pour lava on top. The barrel sets into a crust of salt, and "
               "nothing else makes one.",
               "To automate it, run a pipe of water through a second barrel with sand to get the sea water, and pour "
               "it into a barrel from above, then pour in lava from a crucible line. A hopper below takes the crust "
               "out. A processor line uses a crust for each processor."]),
    gate("charged_redstone", "Charged Redstone", 3.25, 6.84375, item("appflux:charged_redstone", 16),
         after=["mv/mv_hull"],
         text=["Every processor takes a piece of charged redstone as its filling. Put a redstone dust into a charger, "
               "which takes power from the network or from a crank that you turn by hand, and take the charged one out "
               "again. Nothing else charges redstone, because the reaction chamber that did is gone.",
               "To automate it, put a hopper above the charger with redstone dust in a chest on top of it, and "
               "a hopper below the charger over a second chest. Put an energy acceptor against the charger and a "
               "GregTech cable on the acceptor. A processor line takes one piece for each processor."]),
]

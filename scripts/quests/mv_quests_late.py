from quest_data import gate, item, check, quest

LATE_QUESTS = [
    quest("mv_chem", "MV Chemical Reactor", 10, 7.75, item("gtceu:mv_chemical_reactor"),
          after=["mv_hull", "good_circuit", "mv_pump", "miniature/reaction_core"], hide_lines=True,
          text="It runs the same recipes as the LV one, faster, and some that need more power. Polyethylene "
               "saves half of the glue in hulls and three quarters of the gallium in junction diodes."),
    quest("polyethylene", "Polyethylene", 6, 2.5, item("gtceu:polyethylene_plate", 8),
          after=["miniature/core_stock", "good_circuit"],
          text=["Ethylene and oxygen in a chemical reactor. Ethylene comes from ethanol, which wood tar and plants "
                "give, or from oil.",
                "The fluid insulates hulls and diodes, and the sheets go into pipes and casings. This is where the "
                "pack changes from smithing to chemistry."]),
    quest("milestone", "Milestone 1 Complete", 16, 7.75, check(), shape="gear", size=2,
          after=["ae2/autocraft", "integrated", "mv_chem", "mv_motor", "mv_sensor", "miniature/automate",
                 "pocket/large_room"],
          text=["Look around. There is a kiln, a cave of crystals, a pool that eats latex, a rod that waits for a "
                "storm, an altar, and a factory inside a box.",
                "This is the end of the first stretch. High Voltage goes on, with stainless steel and a new coin."]),
    quest("drilling_rig", "Oil from the Void", 12, 4.75, item("gtceu:mv_fluid_drilling_rig"),
          after=["mv_chem", "mv_assembler"],
          text=["There is no ground below your island, but the fluid drilling rig still finds fluid there. "
                "Build it anywhere over the void. It needs an MV energy hatch and an output hatch.",
                "The vein below decides what you get. Every vein is 128 blocks wide, and most of them hold oil. "
                "If yours holds natural gas, build the rig 128 blocks further on.",
                "A prospector shows fluid veins only from HV on, so at MV you have to try a spot."]),
    quest("mv_ores", "Ores for MV", -2, 13,
          [item("gtceu:raw_cobaltite", 4), item("gtceu:raw_vanadium_magnetite", 4)],
          after=["sifting/iron_mesh"],
          text="Crushed diorite gives cobaltite and vanadium magnetite with an iron mesh or better. An orechid "
               "finds them too."),
    quest("platinum", "Platinum", 0, 13.75, item("gtceu:raw_platinum", 4),
          after=["mv_ores", "sifting/diamond_mesh", "sifting/rocks"],
          text="In the sieve, only a diamond mesh gives platinum pieces, and only from crushed diorite. Sift it "
               "compressed, because the pieces are rare."),
    quest("pyrolyse_oven", "Pyrolyse Oven", 10.5, 15, item("gtceu:pyrolyse_oven"),
          after=["mv_power", "mv_motor", "mv_pump", "miniature/thermal_core", "plunger", "etched_rod"], hide_lines=True,
          text="The pyrolyse oven needs MV power, an MV pump, an MV electric piston and a thermal core."),
    gate("pyrolyse_liner", "Pyrolyse Oven Liner", 12.5, 15, item("odd:pyrolyse_oven_liner", 16),
         after=["pyrolyse_oven", "etched_rod"], hide_lines=True,
         text=["Only the pyrolyse oven makes a liner. It takes charcoal dust and an iron plate, one liner per craft. "
               "The MV factory uses one in every pattern provider.",
               "To automate it, feed charcoal dust and iron plates through an input bus into an MV pyrolyse oven, then "
               "take the liners from its output bus. Keep the input stocked: the oven must run for each provider."]),
    quest("mv_storage", "Advanced Storage", 5.75, 1,
          [item("functionalstorage:netherite_upgrade"), item("toms_storage:ts.adv_wireless_terminal")],
          after=["good_circuit", "aluminium", "steam/steel_drawers", "sifting/terminal"], optional=True,
          text="The last drawer upgrade and the long range wireless terminal need aluminium plates and MV circuits "
               "here."),
    gate("bearing", "Oiled Bearings", 0.25, 12.25,
         [item("bloodmagic:alchemytable"), item("odd:oiled_bearing", 8)],
         after=["aluminium", "blood/slate", "blood/weak_orb"],
         text=["Every MV motor takes an oiled bearing, and the pack has no other recipe for the motor. Put two "
               "steel rings and a bottle of plant oil into the alchemy table, with a weak blood orb in its slot, "
               "and four bearings come out for 500 life essence. The table makes the plant oil too, from two wheat "
               "and bone meal. Motors go into everything, so a factory needs hundreds of bearings.",
               "Automate it with hoppers or pipes. One feeds the rings and the oil into the six input slots, and "
               "one takes the bearings from the output. A pipe with a filter for each ingredient keeps the slots "
               "from filling with the wrong thing. The orb draws life essence from your soul network, so keep the "
               "network full."]),
    gate("gasket", "Cut Gaskets", 5.25, 13.25,
         [item("bloodmagic:alchemicalreactionchamber"), item("odd:cut_gasket", 4)],
         after=["bearing", "blood/ritual_stones"],
         text=["Every MV pump takes a cut gasket, besides its two heart valves. Put a rubber plate into the "
               "Alchemical Reaction Chamber and a cutting fluid into its tool slot, and the plate becomes a gasket. "
               "The fluid wears down with every cut. The table makes basic cutting fluid from plant oil, redstone, "
               "gunpowder, sugar, coal dust and a bottle of water, and the chamber itself takes a magician's blood "
               "orb and infused slates.",
               "Hoppers and pipes fill and empty the chamber. Feed the plates from a chest and take the gaskets "
               "from the output. The tool wears out, so put a stack of cutting fluids in a chest and let a hopper "
               "top up the tool slot when one is gone."]),
    gate("etched_rod", "Etched Rods", 7, 12.5,
         [item("bloodmagic:arcaneashes"), item("odd:etched_rod", 8)],
         after=["gasket"],
         text=["Every MV piston takes one etched rod and one forged plunger in place of its two aluminium rods. "
               "Make arcane ashes on the alchemy table, draw a circle with them on the ground, and throw an "
               "aluminium rod and a slate vial into it. The circle changes both into an etched rod and uses up part "
               "of the ashes. A blank slate and five glass make eight slate vials on the table.",
               "A circle works once, so something has to draw it again for every rod. A turtle can do that: it "
               "places the ashes on the floor below it and then drops the rod and the vial down onto the circle. "
               "A second turtle or a hopper collects the rod. Keep a stock of ashes, because every craft wears "
               "them down."]),
    # No place beside the hull is free for a gate at its full size, so this one is drawn smaller.
    gate("metamorphic", "Metamorphic Stone", 2.5, 8.25, [item("botania:marimorphosis"), check()], size=1,
         after=["botania/elemental_runes", "botania/apothecary"],
         text=["Every MV hull takes a block of metamorphic stone. A marimorphosis turns the stone around it into "
               "metamorphic stone, one block at a time, when a pool near it has the mana. The biome decides which "
               "of the eight kinds you get, and a hull takes any of them. Tick this quest when the first block lies "
               "in the flower's range.",
               "Stone has to come to the flower and the new blocks have to leave. A cobblestone generator with a "
               "furnace makes the stone. A turtle sets it around the flower, checks each block with inspect, which "
               "tells plain stone from metamorphic, and digs the ones that changed. Only one in eight stones becomes "
               "the kind that the biome favours, so give the flower many blocks at once."]),
    gate("electrolyzer", "Electrolyzer", 2.5, 14,
         [item("gtceu:lv_electrolyzer"), item("odd:electrolyzed_silicon", 8)],
         after=["lv/power"],
         text=["An electrolyzer splits silicon dioxide into silicon dust. Every silicon boule starts with this "
               "electrolyzed silicon, so the factory needs a steady supply.",
               "Feed silicon dioxide into an LV electrolyzer and pipe the silicon dust and electrolyzed silicon "
               "out to a chest. A hopper or item pipe can keep it running without a player nearby."]),
    gate("electromagnetic_separator", "Electromagnetic Separator", 3, 11.75,
         [item("gtceu:lv_electromagnetic_separator"), item("odd:separated_magnetite", 16)],
         after=["lv/power", "steam/lv_mechanism"],
         text=["The electromagnetic separator turns magnetite dust into separated magnetite. "
               "Every MV electric motor takes separated magnetite.",
               "Feed magnetite dust into an LV electromagnetic separator and send the output to storage. "
               "A hopper or item pipe can feed and empty it while the motor line runs."]),
    gate("thermal_centrifuge", "Thermal Centrifuge", -4, 5.5,
         [item("gtceu:lv_thermal_centrifuge"), item("gtceu:refined_lapis_ore", 16)],
         after=["lv/power"],
         text=["The thermal centrifuge refines crushed lapis ore, which the factory processes by the thousands. "
               "It also extracts the sodalite dust used to make silicon and aluminium.",
               "Feed crushed lapis ore into an LV thermal centrifuge and pipe the refined ore and byproducts "
               "out to separate buffers. Keep the inputs and outputs moving so the factory cannot jam."]),
]

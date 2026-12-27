from quest_data import challenge, check, gate, item, quest, reward  # noqa: F401

QUESTS = [
    gate("insulator", "Stone Insulator", -2, 3.75, item("odd:stone_insulator", 2), after=["steam/lv_casing"],
         text=["Every LV and MV machine hull takes two stone insulators, one beside each cable, and only a chisel "
               "makes them. Craft a chisel from an iron ingot and a stick, smelt stone into smooth stone, then open "
               "the chisel on a block of smooth stone and pick the insulator. One block gives one insulator. The "
               "stonecutter and the saw do not make it.",
               "To automate it, put an andesite casing and a chisel together into a mechanical chisel. Set its filter "
               "to the stone insulator, power it with a shaft, and drop smooth stone on it or feed it from a belt or a "
               "funnel. Without the filter it picks any variant, and the filter keeps it on the insulator. It chisels "
               "with no player near it. You need dozens by MV, because every MV hull takes two as well."]),
    gate("slug", "Carbon Slug", 1, 7.5, item("odd:carbon_slug", 8), after=["hull"],
         text=["Every resistor takes carbon that a campfire baked hard: one slug for every two resistors, or for "
               "every four with annealed wire. Charcoal dust on a lit campfire turns into a slug after thirty "
               "seconds, and a campfire holds four. Coal dust and carbon dust no longer make resistors. Right-click "
               "the dust onto the fire and pick the slug up when it pops out. A circuit takes two resistors, so you "
               "will bake well over a hundred.",
               "To automate it, put a turtle on top of a lit campfire, with a solid block on each of the fire's "
               "other four sides, and a chest of charcoal dust on top of the turtle. Type bake 64. The turtle puts "
               "four dust on the fire, waits, collects the slugs and puts them back into the chest. A row of "
               "campfires with a turtle on each of them beats one fire. A turtle needs no fuel for this and works "
               "with no player near it. Rain does not put a campfire out, but water does."]),
    quest("hull", "LV Machine Hull", 0, 3.75, item("gtceu:lv_machine_hull"),
          after=["insulator", "cable"], shape="gear",
          text="Every LV machine starts with a hull. A hull takes a casing from your mechanical crafters, two "
               "tin cables and two stone insulators from your chisel. You will build dozens, so let the wall of "
               "crafters and the chisel run while you do the rest."),
    quest("cable", "Cables", -2, 1.5, item("gtceu:tin_single_cable", 16), after=["odd2/cables"],
          text="Tin cable carries LV power. Uninsulated wire hurts to touch. Every bit of cable loses some voltage, so "
               "keep the generators close to the machines."),
    quest("motor", "Electric Motor", 2, 3.75, item("gtceu:lv_electric_motor", 2), after=["hull"],
          text=["A magnetic iron rod in a coil of copper wire. Rub an iron rod with redstone for the first few, and "
                "let a polarizer do it later.",
                "Pistons, pumps, conveyors and robot arms all contain motors. When something takes surprisingly many "
                "of your cables, this is where they went."]),
    gate("circuit", "Basic Circuit", 2, 6, item("gtceu:basic_electronic_circuit", 2),
         after=["hull", "electronics/tubes", "odd2/pools", "steam/rubber", "slug"],
         text=["Two vacuum tubes from your deployer line, resistors, and a board that came out of a latex pool. Every "
               "machine from here on needs circuits.",
               "This is where the odd crafts of the steam age come together. If the tubes or the boards still need "
               "your hands, fix that before you build the fifth machine."]),
    quest("power", "LV Power", 4, 3.75, item("gtceu:lv_steam_turbine"),
          after=["circuit", "motor"],
          text=["A steam turbine turns steam from your boilers into LV electricity. It is the first machine to build, "
                "because the others do nothing without it.",
                "One amp of LV is 32 EU per tick. Small machines use a few of them, and the blast furnace at the "
                "end of this tier wants four times that. Plan a place where more turbines fit."]),
    quest("lv_macerator", "LV Macerator", 8, 0, item("gtceu:lv_macerator"), after=["power"],
          text="It works faster than steam and also takes machines apart: a machine that you no longer need becomes "
               "dust of all its metals. Nothing you build by mistake is lost."),
    quest("ore_line", "Twice the Metal", 10, 0, [item("gtceu:lv_ore_washer"), item("gtceu:lv_centrifuge")],
          after=["lv_macerator"], shape="hexagon", optional=True,
          text=["An ore becomes crushed ore, purified ore, purified dust and pure dust. Each step adds a byproduct, "
                "and some metals come from nowhere else.",
                "There are several ways to start: raw ore in a macerator, stones under an anvil, or a sifter. There "
                "are two ways to wash: a washer keeps up with anything, and an encased fan adds nuggets.",
                "Problem: a single jammed byproduct stops the whole line. Give every machine an output that can never "
                "fill up, such as a drawer with a void upgrade."]),
    quest("lv_furnace", "LV Electric Furnace", 8, 2.25, item("gtceu:lv_electric_furnace"), after=["power"],
          text="A furnace that needs no coal. It smelts everything a vanilla furnace does, but not the bricks from "
               "your kiln."),
    gate("wiremill", "LV Wiremill", 6, 8.25, item("gtceu:lv_wiremill"), after=["power"],
         text=["Every MV electric motor takes four cupronickel double wires, and only the wiremill makes them. "
               "The packer's and crafting-grid routes are gone, so the motor line waits for this machine.",
               "To automate it, feed cupronickel ingots from a chest with a hopper or conveyor, and point the output "
               "side into a chest with a filtered pipe. Keep the wiremill powered; "
               "the LV machine can make the MV wire."]),
    gate("bender", "LV Bender", 6, 0, item("gtceu:lv_bender"), after=["power"],
         text=["Every MV machine casing takes aluminium plates, and only a bender makes them from aluminium ingots. "
               "The cutter, extruder, fluid solidifier, forge hammer and crafting-grid routes are gone.",
               "To automate it, feed aluminium ingots from a chest with a hopper or conveyor, then point the bender's "
               "output into a chest with a filtered pipe. Keep it powered; "
               "the LV machine can run this MV supply line."]),
    gate("assembler", "LV Assembler", 12, 5.25, item("gtceu:lv_assembler"),
         after=["power", "steam/lv_mechanism"],
         text=["The assembler makes better circuits and most machine parts. Its two robot arms and two conveyor "
               "modules take one LV mechanism each.",
               "It is the first machine that a pattern or a pipe can feed with six things at once. Give it a "
               "programmed circuit when two recipes share their ingredients."]),
]

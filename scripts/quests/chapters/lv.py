from quest_data import challenge, check, gate, item, quest, reward

TITLE = "4. Low Voltage"
ICON = "gtceu:lv_machine_hull"
GROUP = "milestone1"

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
                "end of this tier wants four times that. Plan a place where more turbines fit.",
                "Claim either coin reward to open a 5-by-5 chunk building area."]),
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
    quest("coils", "Cupronickel Coils", 16, 3.75, item("gtceu:cupronickel_coil_block", 16),
          after=["miniature/coil_field"],
          text=["The electric blast furnace takes sixteen coils, and they only come from a miniaturization field. "
                "Three fields give eighteen.",
                "That is 36 windings of cupronickel wire and bronze foil, 24 frame boxes and nine blocks of "
                "firebricks. The two spare coils go into your first thermal cores."]),
    gate("ebf", "Electric Blast Furnace", 18, 5.25, item("gtceu:electric_blast_furnace"), after=["assembler", "coils"],
         text=["It smelts aluminium, which every MV machine is made of. The controller sits on eleven or more "
               "heatproof casings with two rings of coils above them.",
               "Aluminium needs 120 EU per tick, so give the furnace two LV energy hatches with two amps each. A "
               "muffler and a maintenance hatch belong to it as well."],
         choice=[reward("gtceu:heatproof_machine_casing", 4), reward("odd:cupronickel_winding", 12),
                 reward("odd:unfired_firebricks", 16)]),
    quest("chem", "LV Chemical Reactor", 14, 3.75, item("gtceu:lv_chemical_reactor"), after=["assembler"],
          text=["Plastics, acids and etchants start here. The reactor etches a bare phenolic board with silver foil "
                "and an etchant into a printed board. The slate went into the bare board in the assembler, so the "
                "reactor takes none.",
                "Build two. One of them will be busy with polyethylene for the rest of the tier."]),
    quest("sifter", "LV Sifter", 18, 2.25, item("gtceu:lv_sifter"), after=["power"],
          text=["The sifter sieves without you. It gives the same drops as a sieve, and it takes compressed "
                "blocks too.",
                "Put a mesh in the second input slot. The sifter does not use the mesh up, but a better mesh "
                "gives better drops, just as it does in a sieve."]),
    challenge("endless_ore", "An Island That Feeds Itself", 22, 2.25, check(), after=["sifter", "crafting_terminal"],
              icon="allthecompressed:gravel_1x",
              text=["Join the first links of the chain: a cobblestone generator, forge hammers that crush it into "
                    "gravel, sand and dust, a packer or crafters that compress it, and sifters at the end.",
                    "Problem: one stream has to feed four sifters with different blocks. Take each block out where it "
                    "appears, and let only the rest go on to the next hammer.",
                    "Failure: a full drawer of flint stops the sifter that also finds your iron. Decide for every drop "
                    "whether it is stored, used or destroyed. Tick this quest when raw iron rises while you do "
                    "nothing."],
              choice=[reward("functionalstorage:gold_upgrade", 2), reward("exnihilosequentia:diamond_mesh", 1),
                      reward("create:item_vault", 6)]),
    quest("crafting_terminal", "Crafting Terminal", 20, 1, item("toms_storage:ts.crafting_terminal"),
          after=["sifter", "sifting/terminal"], optional=True,
          text="This terminal has a crafting grid that takes its ingredients straight from your storage."),
    quest("controller", "Storage Controller", 20, 3.75, item("functionalstorage:storage_controller"), after=["sifter"],
          optional=True,
          text="Link drawers to the controller with the linking tool. The controller sorts whatever you put "
               "into it, so one pipe can fill all of your drawers."),
    quest("create_motor", "Rotation from Electricity", 6, 5.25, item("createaddition:electric_motor"),
          after=["power"],
          text=["This motor turns LV power into rotation for Create. Connect a GregTech cable to it and set the speed "
                "on its side. Mechanical crafters make it.",
                "Power only flows this way in this pack. Nothing turns rotation back into electricity. One motor on "
                "one amp of LV power is worth about 23 large water wheels, so build your Create factory on motors "
                "from here on."]),
    quest("aluminium_ore", "Aluminium Ore", 20, 5.25, item("gtceu:raw_aluminium", 16), after=["ebf", "sifting/rocks"],
          text="Crushed andesite gives aluminium pieces with an iron mesh or better, and four pieces make one "
               "raw aluminium. Macerate raw aluminium instead of smelting it at once, because you get more "
               "metal that way. An anvil on compressed andesite gives bauxite, which holds aluminium as well."),
    quest("diode_ores", "Gallium and Arsenic", 14, 8, [item("gtceu:raw_realgar", 4), item("gtceu:raw_sphalerite", 4)],
          after=["assembler", "sifting/rocks"],
          text=["The first diodes in good circuits are made of gallium arsenide. Realgar from crushed andesite gives "
                "arsenic in a centrifuge. Sphalerite, which you make from zinc pieces, gives a little gallium in "
                "an electrolyzer. Refined bauxite gives gallium too.",
                "The dust alone is no diode yet. It has to learn which way is forward, and a pool of mana teaches it, "
                "four junctions from each pile."]),
    quest("mint", "Mint Your Own Coins", 16, 7.5,
          [item("gtceu:lv_forming_press"), item("odd:coin_mold"), item("odd:steel_coin", 8)],
          after=["assembler"], optional=True,
          text=["Shape an empty mold with a file to get a coin mold. A forming press with this mold turns bronze "
                "plates into bronze coins and steel plates into steel coins. The mold is not used up.",
                "Each tier has its own coin, made of its own metal in a forming press of its own voltage. All coins "
                "cost about the same for their worth, so mint the metal that you have too much of."]),
]

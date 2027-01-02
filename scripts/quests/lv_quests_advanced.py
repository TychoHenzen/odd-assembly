from quest_data import challenge, check, gate, item, quest, reward

QUESTS = [
    gate("assembler", "LV Assembler", 11.75, 1.5, item("gtceu:lv_assembler"),
         after=["power", "steam/lv_mechanism"],
         text=["The assembler makes better circuits and most machine parts. Its two robot arms and two conveyor "
               "modules take one LV mechanism each.",
               "It is the first machine that a pattern or a pipe can feed with six things at once. Give it a "
               "programmed circuit when two recipes share their ingredients."]),
    quest("coils", "Cupronickel Coils", 14.5, 3, item("gtceu:cupronickel_coil_block", 16),
          after=["miniature/coil_field"],
          text=["The electric blast furnace takes sixteen coils, and they only come from a miniaturization field. "
                "Three fields give eighteen.",
                "That is 36 windings of cupronickel wire and bronze foil, 24 frame boxes and nine blocks of "
                "firebricks. The two spare coils go into your first thermal cores."]),
    gate("ebf", "Electric Blast Furnace", 14.5, 1.5, item("gtceu:electric_blast_furnace"), after=["assembler", "coils"],
         text=["It smelts aluminium, which every MV machine is made of. The controller sits on eleven or more "
               "heatproof casings with two rings of coils above them.",
               "Aluminium needs 120 EU per tick, so give the furnace two LV energy hatches with two amps each. A "
               "muffler and a maintenance hatch belong to it as well."],
         choice=[reward("gtceu:heatproof_machine_casing", 4), reward("odd:cupronickel_winding", 12),
                 reward("odd:unfired_firebricks", 16)]),
    quest("chem", "LV Chemical Reactor", 11.75, 3, item("gtceu:lv_chemical_reactor"), after=["assembler"],
          text=["Plastics, acids and etchants start here. The reactor etches a bare phenolic board with silver foil "
                "and an etchant into a printed board. The slate went into the bare board in the assembler, so the "
                "reactor takes none.",
                "Build two. One of them will be busy with polyethylene for the rest of the tier."]),
    quest("sifter", "LV Sifter", 9.75, 3, item("gtceu:lv_sifter"), after=["power"],
          text=["The sifter sieves without you. It gives the same drops as a sieve, and it takes compressed "
                "blocks too.",
                "Put a mesh in the second input slot. The sifter does not use the mesh up, but a better mesh "
                "gives better drops, just as it does in a sieve."]),
    challenge("endless_ore", "An Island That Feeds Itself", 9.75, 7, check(), after=["sifter", "crafting_terminal"],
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
    quest("crafting_terminal", "Crafting Terminal", 11.75, 5, item("toms_storage:ts.crafting_terminal"),
          after=["sifter", "sifting/terminal"], optional=True,
          text="This terminal has a crafting grid that takes its ingredients straight from your storage."),
    quest("controller", "Storage Controller", 8.5, 4.25, item("functionalstorage:storage_controller"), after=["sifter"],
          optional=True,
          text="Link drawers to the controller with the linking tool. The controller sorts whatever you put "
               "into it, so one pipe can fill all of your drawers."),
    quest("create_motor", "Rotation from Electricity", 7.25, 4.5, item("createaddition:electric_motor"),
          after=["power"],
          text=["This motor turns LV power into rotation for Create. Connect a GregTech cable to it and set the speed "
                "on its side. Mechanical crafters make it.",
                "Power only flows this way in this pack. Nothing turns rotation back into electricity. One motor on "
                "one amp of LV power is worth about 23 large water wheels, so build your Create factory on motors "
                "from here on."]),
    quest("aluminium_ore", "Aluminium Ore", 16, 1.5, item("gtceu:raw_aluminium", 16), after=["ebf", "sifting/rocks"],
          text="Crushed andesite gives aluminium pieces with an iron mesh or better, and four pieces make one "
               "raw aluminium. Macerate raw aluminium instead of smelting it at once, because you get more "
               "metal that way. An anvil on compressed andesite gives bauxite, which holds aluminium as well."),
    quest("diode_ores", "Gallium and Arsenic", 11.75, 0,
          [item("gtceu:raw_realgar", 4), item("gtceu:raw_sphalerite", 4)],
          after=["assembler", "sifting/rocks"],
          text=["The first diodes in good circuits are made of gallium arsenide. Realgar from crushed andesite gives "
                "arsenic in a centrifuge. Sphalerite, which you make from zinc pieces, gives a little gallium in "
                "an electrolyzer. Refined bauxite gives gallium too.",
                "The dust alone is no diode yet. It has to learn which way is forward, and a pool of mana teaches it, "
                "four junctions from each pile."]),
    quest("mint", "Mint Your Own Coins", 13.25, 3,
          [item("gtceu:lv_forming_press"), item("odd:coin_mold"), item("odd:steel_coin", 8)],
          after=["assembler"], optional=True,
          text=["Shape an empty mold with a file to get a coin mold. A forming press with this mold turns bronze "
                "plates into bronze coins and steel plates into steel coins. The mold is not used up.",
                "Each tier has its own coin, made of its own metal in a forming press of its own voltage. All coins "
                "cost about the same for their worth, so mint the metal that you have too much of."]),
]

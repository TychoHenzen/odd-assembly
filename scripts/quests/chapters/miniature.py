from quest_data import challenge, check, gate, item, quest, reward

TITLE = "Miniaturization"
ICON = "compactcrafting:field_projector"
GROUP = "odd"

QUESTS = [
    quest("projectors", "Field Projectors", 0, 5.25, item("compactcrafting:field_projector", 4),
          after=["steam/pbf", "odd2/diamonds", "steam/alloy"], shape="gear",
          subtitle="Honey, I shrunk the factory",
          text=["Four field projectors that face each other create a miniaturization field. Blocks in the field and a "
                "catalyst thrown into it are compressed into something new.",
                "For the smallest field, choose the middle block of the field first. Then put a projector four blocks "
                "away from it on each of the four sides, all at the same height, and let them all face the middle. The "
                "field is three blocks wide, long and high.",
                "Heating coils, machine frames, the core of every MV machine and the rooms at the end of the tier all come "
                "out of such a field. The layouts differ, and the field stays the same."]),
    gate("coil_field", "Shrinking a Coil", 4, 9.75, [item("odd:cupronickel_winding", 12), item("gtceu:cupronickel_coil_block", 6)],
         after=["projectors", "lv/wiremill"],
         text=["Heating coils are too tightly wound for hands or an assembler. Build them large and shrink them.",
               "A winding stands in the middle of each side in all three layers, bronze frame boxes stand in the corners "
               "of the lower and upper layer, and a column of three firebricks fills the middle. The recipe viewer shows "
               "the layout. Throw a tin alloy ingot in, and six coils come out.",
               "An electric blast furnace takes sixteen coils, so plan for three fields. Now you know why the kiln should "
               "still be standing."]),
    quest("first_craft", "Miniaturized Frame", 2, 3, item("odd:miniaturized_frame", 4),
          after=["projectors", "steam/steel"],
          text=["Every MV machine hull takes one miniaturized frame. One field gives four of them.",
                "Put a redstone block in the middle of the field and 26 steel frame boxes around it, so that the whole "
                "field is full. Then throw one ender pearl into the field and wait ten seconds.",
                "Do it by hand once. After that you will want a turtle, because sixty MV machines take fifteen fields "
                "and 390 frame boxes."]),
    quest("turtle", "Turtle", 8, 0.75, item("computercraft:turtle_normal"),
          after=["steam/precision", "steam/pbf", "steam/alloy"], size=1.25,
          text=["Turtles place blocks, drop items and use tools, so they can run most odd crafts of this pack. Each one "
                "takes a precision mechanism.",
                "This pack adds seven programs to every turtle. The program field builds fields, tend looks after kilns and "
                "crystals, dip works a pool, blast and strike use explosions and lightning, runes fills the runic altar and "
                "latex empties the tree taps. Type the name alone and most of them tell you how to use them.",
                "They are plain text files that you can read and copy. A program that does two of these jobs in "
                "turn is yours to write.",
                "Turtles burn coal to move. The programs take it from the supply chest."]),
    quest("chunky", "Chunk Controller", 10, 0, item("advancedperipherals:chunk_controller"), after=["turtle"],
          text="Equip a turtle with a chunk controller and it keeps its own chunk loaded while it works. Put the whole "
               "machine inside one chunk, because the chunks next to it can still unload."),
    quest("automate", "Automated Miniaturization", 12, 1.5, [check(), item("compactcrafting:match_proxy")], shape="hexagon",
          after=["turtle", "first_craft"],
          text=["The program field builds the pattern, throws the catalyst and collects the result, again and again.",
                "Put the turtle above the middle of the field, with one empty block between the turtle and the field. "
                "Put a chest in front of the turtle for supplies and a chest behind it for the products. The field needs "
                "solid ground below it.",
                "Sneak and click one of the projectors with a match field proxy, and then put the proxy on top of the "
                "turtle. It tells the turtle when the pattern is right and when the field is done.",
                "Type field miniaturized_frame list to see what the chest needs, and add coal. Then type field "
                "miniaturized_frame, or field miniaturized_frame 15 to stop after fifteen fields. An assembler makes the "
                "frame boxes from steel rods, and a mob farm gives the pearls.",
                "To start it again after a restart, type edit startup and write shell.run(\"field miniaturized_frame\") into "
                "the file. The turtle remembers which step it was on. Tick this quest when it runs."]),
    challenge("shared_field", "One Field, Many Products", 14, 9, check(), after=["automate", "coil_field"],
              icon="compactcrafting:match_proxy",
              text=["You now need frames, two kinds of coils and four kinds of cores. Seven fields with seven turtles work, "
                    "and take a lot of room and pearls of patience.",
                    "One field can make them all. Write a startup file that runs one program after the other, for example "
                    "field forge_core 2 and then field thermal_core 1. A single chest can hold the supplies of several "
                    "layouts, if nothing in it can crowd out the rest.",
                    "Failure: a missing block stops the turtle and everything after it in the list. Give each product its "
                    "own stock check, or accept a second field for whatever runs out most."],
              choice=[reward("compactcrafting:field_projector", 4), reward("odd:miniaturized_frame", 8),
                      reward("minecraft:ender_pearl", 16)]),

    # The four cores
    gate("cores", "Machine Cores", 4, 4.5, check(), after=["first_craft", "mv/mv_hull", "odd2/harness"], icon="odd:forge_core",
         subtitle="Not every machine is alike",
         text=["An MV machine is not built from a hull. It is built from a core, and a core is four hulls shrunk around a "
               "wiring harness, together with whatever that kind of machine lives on.",
               "There are four kinds. Forge cores hit and cut, thermal cores burn, reaction cores stir and pump, and logic "
               "cores decide. One field gives four of a kind, so a new field always means four new machines.",
               "Hatches, buses, transformers and the ME controller still take a plain hull."]),
    quest("forge_core", "Forge Core", 10, 6, item("odd:forge_core", 4),
          after=["cores", "odd2/clad",
                 "machine_gates/packer", "machine_gates/canner", "machine_gates/fluid_heater"],
          text=["For benders, lathes, cutters, wiremills, macerators, compressors, forming presses and their like.",
                "The floor and the lid are ten blocks of explosion-clad steel with steel frame boxes in the corners. Between them "
                "stand four gearboxes, the hulls and the harness. The catalyst is an LV piston.",
                "The blast site sets the pace here, because each field uses up a whole blast."]),
    quest("thermal_core", "Thermal Core", 6, 8, item("odd:thermal_core", 4),
          after=["cores", "odd2/clad", "coil_field",
                 "machine_gates/packer", "machine_gates/canner", "machine_gates/fluid_heater"],
          text=["For furnaces, alloy smelters, arc furnaces, extruders, turbines and the pyrolyse oven.",
                "It takes ten blocks of clad steel, eight of firebricks and four canned coil corners, and blaze powder is the catalyst. A blast, a kiln "
                "and another field all work for this one, so make it the last of the four that you automate."]),
    quest("reaction_core", "Reaction Core", 10, 3, item("odd:reaction_core", 4),
          after=["cores", "botania/mana_pool", "blood/slate", "botania/endoflame", "botania/wand",
                 "machine_gates/packer", "machine_gates/canner", "machine_gates/fluid_heater"],
          text=["For chemical reactors, electrolyzers, centrifuges, mixers, autoclaves and pumps.",
                "Ten fluid tanks and eight mana glass hold the liquid, solid steel casings hold the pressure, and a blank slate wakes "
                "the core up. Glass becomes mana glass in a mana pool."]),
    quest("logic_core", "Logic Core", 8, 6.75, item("odd:logic_core", 4),
          after=["cores", "ae2/charged",
                 "machine_gates/packer", "machine_gates/canner", "machine_gates/fluid_heater"],
          text=["For assemblers, circuit assemblers, laser engravers, scanners and polarizers.",
                "It is made of quartz glass, ten redstone blocks and four computers, and a charged certus crystal is the catalyst. "
                "The computers are the ones that you know from the turtles.",
                "The next thunderstorm decides when you get your first MV assembler. Collect crystals early."]),
    gate("core_stock", "Sixteen Machines", 12, 7.5,
         [item("odd:forge_core", 4), item("odd:thermal_core", 4), item("odd:reaction_core", 4), item("odd:logic_core", 4)],
         after=["forge_core", "thermal_core", "reaction_core", "logic_core"],
         text=["Keep four of each kind in stock and a new machine is only ever a crafting table away.",
               "A level emitter on a drawer or a requester can tell the turtles when to start. A redstone signal is all a "
               "startup file has to look at."],
         choice=[reward("gtceu:good_electronic_circuit", 4), reward("odd:wiring_harness", 2), reward("odd:clad_steel", 16)]),
    quest("kanthal", "Kanthal", 6, 11.25, [item("gtceu:hot_kanthal_ingot"), item("gtceu:kanthal_ingot", 8)],
          after=["mv/ebf_mv"],
          text=["Kanthal is iron, aluminium and chromium. The electric blast furnace needs two MV energy hatches for it.",
                "The ingots come out hot, and a chemical bath is the slow way to cool them. Throw them into a pool of water "
                "instead. Each takes eight seconds, and the steam takes the pool with it after about eight ingots.",
                "The sieve gives chromium only inside rubies, which you split in an electrolyzer. An orechid grows chromite, "
                "which holds much more of it."]),
    quest("kanthal_coils", "Kanthal Coils", 8, 11.25, [item("odd:kanthal_winding", 12), item("gtceu:kanthal_coil_block", 16)],
          after=["kanthal"], optional=True, size=1.25,
          text="The layout is the one of the cupronickel coil, with kanthal windings and a copper ingot as the catalyst. The "
               "blast furnace becomes hotter and wastes less energy on everything it could do before."),
]

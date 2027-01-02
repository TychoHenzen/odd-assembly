from quest_data import challenge, check, gate, item, quest, reward

QUESTS = [
    quest("projectors", "Field Projectors", 2.90625, 3.125, item("compactcrafting:field_projector", 4),
          after=["steam/pbf", "odd2/diamonds", "steam/alloy"], shape="gear",
          subtitle="Honey, I shrunk the factory",
          text=["Four field projectors that face each other create a miniaturization field. Blocks in the field and a "
                "catalyst thrown into it are compressed into something new.",
                "For the smallest field, choose the middle block of the field first. Then put a projector four blocks "
                "away from it on each of the four sides, all at the same height, and let them all face the middle. The "
                "field is three blocks wide, long and high.",
                "Heating coils, machine frames, the core of every MV machine and the rooms at the end of the tier all come "
                "out of such a field. The layouts differ, and the field stays the same."]),
    gate("coil_field", "Shrinking a Coil", 4.40625, 1.625,
          [item("odd:cupronickel_winding", 12), item("gtceu:cupronickel_coil_block", 6)],
         after=["projectors", "lv/wiremill"],
         text=["Heating coils are too tightly wound for hands or an assembler. Build them large and shrink them.",
               "A winding stands in the middle of each side in all three layers, bronze frame boxes stand in the corners "
               "of the lower and upper layer, and a column of three firebricks fills the middle. The recipe viewer shows "
               "the layout. Throw a tin alloy ingot in, and six coils come out.",
               "An electric blast furnace takes sixteen coils, so plan for three fields. Now you know why the kiln should "
               "still be standing."]),
    quest("first_craft", "Miniaturized Frame", 1.375, 4.65625, item("odd:miniaturized_frame", 4),
          after=["projectors", "steam/steel"],
          text=["Every MV machine hull takes one miniaturized frame. One field gives four of them.",
                "Put a redstone block in the middle of the field and 26 steel frame boxes around it, so that the whole "
                "field is full. Then throw one ender pearl into the field and wait ten seconds.",
                "Do it by hand once. After that you will want a turtle, because sixty MV machines take fifteen fields "
                "and 390 frame boxes."]),
    quest("turtle", "Turtle", 1.375, 0.25, item("computercraft:turtle_normal"),
          after=["steam/precision", "steam/pbf", "steam/alloy"], size=1.25,
          text=["Turtles place blocks, drop items and use tools, so they can run most odd crafts of this pack. Each one "
                "takes a precision mechanism.",
                "This pack adds seven programs to every turtle. The program field builds fields, tend looks after kilns and "
                "crystals, dip works a pool, blast and strike use explosions and lightning, runes fills the runic altar and "
                "latex empties the tree taps. Type the name alone and most of them tell you how to use them.",
                "They are plain text files that you can read and copy. A program that does two of these jobs in "
                "turn is yours to write.",
                "Turtles burn coal to move. The programs take it from the supply chest."]),
    quest("chunky", "Chunk Controller", 0, 1.625, item("advancedperipherals:chunk_controller"), after=["turtle"],
          text="Equip a turtle with a chunk controller and it keeps its own chunk loaded while it works. Put the whole "
               "machine inside one chunk, because the chunks next to it can still unload."),
    quest("automate", "Automated Miniaturization", 1.375, 1.625,
          [check(), item("compactcrafting:match_proxy")], shape="hexagon",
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
    challenge("shared_field", "One Field, Many Products", 2.625, 1.625, check(), after=["automate", "coil_field"],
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
]

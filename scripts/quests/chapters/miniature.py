from quest_data import check, item, quest

TITLE = "4. Odd Assembly: Miniaturization"
ICON = "compactcrafting:field_projector"
GROUP = "milestone1"

QUESTS = [
    quest("projectors", "Field Projectors", 0, 0, item("compactcrafting:field_projector", 4),
          text=["Four field projectors that face each other create a miniaturization field. Blocks in the field and a "
                "catalyst thrown into it are compressed into something new.",
                "For the smallest field, choose the middle block of the field first. Then put a projector four blocks "
                "away from it on each of the four sides, all at the same height, and let them all face the middle. The "
                "field is three blocks wide, long and high."]),
    quest("first_craft", "Miniaturized Frame", 2, 0, item("odd:miniaturized_frame", 4),
          after=["projectors", "steam/steel"],
          text=["Every MV machine hull takes one miniaturized frame. One field gives four of them.",
                "Put a redstone block in the middle of the field and 26 steel frame boxes around it, so that the whole "
                "field is full. Then throw one ender pearl into the field and wait ten seconds.",
                "Do it by hand once. After that you will want a turtle, because sixty MV machines take fifteen fields "
                "and 390 frame boxes."]),
    quest("turtle", "Turtle", 4, -1, item("computercraft:turtle_normal"), after=["steam/precision"],
          text=["Turtles place blocks, drop items and use tools, so they run the odd machines of this pack. Each one "
                "takes a precision mechanism.",
                "This pack adds four programs to every turtle. Type frames for miniaturized frames, runes for Botania "
                "runes, diamonds for industrial diamonds or latex for tree taps. The quest of each machine shows where "
                "the turtle and its chests go.",
                "Turtles burn coal to move. The programs take it from the supply chest."]),
    quest("chunky", "Chunk Controller", 6, -1, item("advancedperipherals:chunk_controller"), after=["turtle"],
          text="Equip a turtle with a chunk controller and it keeps its own chunk loaded while it works. Put the whole "
               "machine inside one chunk, because the chunks next to it can still unload."),
    quest("automate", "Automated Miniaturization", 6, 1, [check(), item("compactcrafting:match_proxy")],
          after=["turtle", "first_craft"],
          text=["The program frames builds the field, throws the pearl and collects the frames, again and again.",
                "Put the turtle above the middle of the field, with one empty block between the turtle and the field. "
                "Put a chest in front of the turtle for supplies and a chest behind it for the frames. The field needs "
                "solid ground below it.",
                "Sneak and click one of the projectors with a match field proxy, and then put the proxy on top of the "
                "turtle. It tells the turtle when the pattern is right and when the field is done.",
                "Fill the supply chest with steel frame boxes, redstone blocks, ender pearls and coal. Open the turtle "
                "and type frames, or frames 15 to stop after fifteen fields. An assembler makes the frame boxes from "
                "steel rods, and a mob farm gives the pearls.",
                "To start it again after a restart, type edit startup and write shell.run(\"frames\") into the file. "
                "The turtle remembers which step it was on. Tick this quest when it runs."]),
]

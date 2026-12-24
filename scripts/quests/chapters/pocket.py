from quest_data import challenge, check, gate, item, quest, reward

TITLE = "Pocket Dimensions"
ICON = "compactmachines:machine_large"
GROUP = "odd"

QUESTS = [
    gate("anchor", "The Pocket Anchor", 0, 3, item("odd:pocket_anchor", 4),
         after=["miniature/core_stock", "electronics/develop", "electronics/junction", "blood/heart_valve", "mv/mv_emitter",
                "mv/mv_sensor", "ae2/charged", "odd2/advanced_table"],
         subtitle="Everything you have built, in one item",
         text=["Four kinds of cores, developed wafers, doped junctions, heart valves, charged certus, and an emitter between "
               "two sensors. The advanced crafting table joins them into four anchors.",
               "There is no new trick in this recipe. It asks whether the lines that you built are still running. If all of "
               "them are, the 25 cells fill themselves."],
         choice=[reward("compactcrafting:field_projector", 4), reward("odd:wiring_harness", 4), reward("computercraft:turtle_advanced", 2)]),
    gate("facade_covers", "Facade Covers", 1, 0.75, item("gtceu:facade_cover", 4), after=["anchor"],
         text=["A facade cover looks like a block. Put an iron plate and any full block in a crafting grid, and "
               "you get six covers that wear that block's look.",
               "Each 8 walls take one, so a room asks for four. A molecular assembler or Create's mechanical "
               "crafters make them without you.",
               "A facade cover put on the side of a GregTech machine makes that side look like the block."]),
    quest("walls", "Compact Machine Walls", 2, 2.25, item("compactmachines:wall", 26), after=["anchor", "facade_covers"],
          text="Eight blocks of polished deepslate and one facade cover make eight walls. The orechid is not the "
               "only use for deepslate."),
    gate("first_room", "A Room in a Box", 4, 3.75, [item("compactmachines:machine_tiny"), item("compactmachines:personal_shrinking_device")],
         after=["anchor", "walls"],
         text=["A field of 26 walls around one block, with a pocket anchor thrown in, shrinks into a compact machine. The "
               "block in the middle decides the size of the room.",
               "Put the machine down and click it with a personal shrinking device to go in. Click the device in the air to "
               "come out again.",
               "Three warnings. Items that lie or break right under the ceiling can disappear, so leave the top row free. "
               "Redstone does not pass through the walls. And a room stops when nobody is inside, unless something keeps it "
               "loaded."]),
    quest("tunnels", "Tunnels", 6, 4.5, item("compactmachines:tunnel", 2), after=["first_room"],
          text=["A tunnel in the wall of a room leads to one side of the machine outside. There are tunnels for items, for "
                "fluids and for energy, and each side of the machine can have one of each.",
                "The energy tunnel carries FE. A GregTech cable outside can feed it, and Create's electric motor and the ME "
                "energy acceptor inside can use it. GregTech machines cannot. For those, send steam in through a fluid "
                "tunnel and let a turbine stand in the room."]),
    quest("room_loading", "Keep the Room Awake", 6, 3, check(), after=["first_room", "miniature/chunky"],
          icon="advancedperipherals:chunk_controller",
          text=["No room is larger than one chunk. One turtle with a chunk controller inside keeps all of it running, even "
                "when you are far away, and it can do a job at the same time.",
                "The machine block outside needs a loaded chunk as well, or its tunnels carry nothing. Tick this quest when a "
                "room went on working without you."]),
    gate("large_room", "The Shrunken Workshop", 8, 3.75, item("compactmachines:machine_large"), after=["tunnels", "room_loading"],
         text=["A large room is nine blocks wide, long and high. Four projectors and a small field need exactly nine by nine. "
               "This is no accident.",
               "Build a field with its turtle in the room, send supplies in through one tunnel and take cores out through "
               "another. From outside, your whole miniaturization plant is a single block that turns steel into cores."]),
    challenge("field_in_box", "A Field in a Box in a Field", 10, 4.5, [check(), item("odd:miniaturized_frame", 16)],
              after=["large_room", "miniature/automate"], icon="odd:pocket_anchor",
              text=["Run a field inside a room, and let it make frames for the next rooms.",
                    "The turtle sits three blocks above the middle of the field, with the proxy on top. Supplies arrive at the "
                    "wall, so a pipe or a second turtle has to carry them up to its chest. Keep everything away from the "
                    "ceiling."]),
    challenge("night_shift", "The Night Shift", 10, 0, check(), after=["large_room", "electronics/litho_line"],
              icon="minecraft:glowstone",
              text=["It is always midnight inside a room, and it never storms there. Kilns, pools and drips do not mind. "
                    "Wafers do.",
                    "Move your lithography into a room and give it lamps. You get a chip plant that you can pick up and "
                    "carry."]),
    quest("giant_room", "Room for More", 10, 3, item("compactmachines:machine_giant"), after=["large_room"], optional=True,
          text="Eleven blocks in every direction, with a diamond block in the middle of its field. The largest size of all "
               "waits for a tier that has netherite to spare."),
]

from quest_data import item, quest  # noqa: F401

TITLE = "Create"
ICON = "create:mechanical_arm"
GROUP = "guides"

# Every quest here asks for a part that "3. Steam Age" does not ask for. What the Steam Age asks for
# (the press, the mixer, the fan, the vault, the saw, the deployer) has no second quest in this chapter.
# The needs check in check_pack.py decides which Steam Age quest a part waits for.
QUESTS = [
    quest("gearbox", "Gearbox", 0, 0, item("create:gearbox"), after=["steam/water_wheel"],
          text=["A gearbox sends rotation around a corner and out of its other sides, and the side opposite "
                "the input turns the other way. One water wheel can run two lines that point in different "
                "directions this way, without a long chain of cogwheels.",
                "Wrench the gearbox to see where the shafts attach. It never slows or speeds the rotation. "
                "Large and small cogwheels do that."]),
    quest("stressometer", "Stressometer", 2, 0, item("create:stressometer"), after=["gearbox", "sifting/dust"],
          text=["A stressometer on a shaft shows how much stress the line has used and how much it can give. "
                "Water wheels, windmills and steam engines give little here, so read it before you add a "
                "machine to the line.",
                "The wall of mechanical crafters for the LV casing takes 50 stress units for each RPM, and "
                "four water wheels run it at 8 RPM. A stressometer shows whether your line can carry it."]),
    quest("belt", "Mechanical Belt", 0, 2, item("create:belt_connector", 4), after=["steam/water_wheel"],
          text=["A belt joins two shafts or cogwheels and carries whatever lies on it. Stand a shaft at each "
                "end, click one with the belt, then the other, and the belt lays itself between them.",
                "Most lines of this pack run on belts: deployers stand beside one and press the parts that "
                "pass. Precision mechanisms and LV mechanisms are made that way."]),
    quest("funnel", "Andesite Funnel", 2, 2, item("create:andesite_funnel", 2), after=["belt"],
          text=["A funnel puts items from a chest or a belt into the other one, and it takes only what its "
                "side faces. Set one beside a belt to lift the finished part into a chest, and one above a "
                "belt to feed it from a chest.",
                "The quests for the fan and for the LV casing wall both end in a funnel: one puts the washed "
                "ore into a chest, and the others feed the crafters."]),
    quest("tunnel", "Brass Tunnel", 4, 2, item("create:brass_tunnel", 2),
          after=["funnel", "island/flint_mesh", "sifting/dust"],
          text=["A brass tunnel sits over a belt, lets items go on and sends some of them to the belts at "
                "its sides. Give it a filter and it sends only what matches.",
                "Use it where one belt carries a mix, such as steel plates and small gears for a line of "
                "deployers. The tunnel puts each item on the belt that wants it, so no chest sits in the way."]),
    quest("arm", "Mechanical Arm", 6, 2, item("create:mechanical_arm"),
          after=["tunnel", "steam/precision", "steam/crafters"],
          text=["An arm lifts items from one block with an inventory and drops them into another, as far as "
                "its reach goes. Point it at its input and its outputs with the wrench, then pick the order "
                "in which it serves them.",
                "An arm needs a precision mechanism, which is why it waits for that quest. Put an arm between "
                "an item vault and a ring of deployers and presses, and one arm serves them all without a "
                "belt."]),
    quest("pump", "Pump and Pipes", 0, 4, [item("create:mechanical_pump"), item("create:fluid_pipe", 8)],
          after=["steam/water_wheel", "island/flint_mesh"],
          text=["A pump pushes fluid through pipes in the direction of the arrow on it. Pipes need no "
                "power, and a pipe next to a tank, a basin or a spout joins it.",
                "The pack runs on fluids: latex for rubber, creosote for treated wood and the photoresist "
                "that the spout of the wafer line pours. A pump carries them from the tank where you make "
                "them to the machine that eats them, and a wrench on a pipe closes a side."]),
    quest("bearing", "Bearing and Super Glue", 0, 6, [item("create:mechanical_bearing"), item("create:super_glue")],
          after=["steam/water_wheel"],
          text=["A bearing turns a whole group of blocks around itself. Super glue binds the blocks next to "
                "each other so that they move as one piece, and blocks that you do not glue stay behind.",
                "A saw cuts whole trees when it moves on a contraption, as the saw quest of the Steam Age "
                "says, and a bearing is how you build that contraption."]),
    quest("drill", "Mechanical Drill", 2, 6, item("create:mechanical_drill"), after=["bearing"],
          text=["A drill breaks the block in front of it, again and again, while it turns. Standing still "
                "it breaks each block that a cobblestone generator makes. On a bearing it digs through rock.",
                "That is the first link of the chain in \"An Island That Feeds Itself\": a drill at the "
                "cobblestone generator gives the forge hammers their stone without your arm."]),
]

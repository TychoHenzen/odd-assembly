from quest_data import challenge, check, gate, item, quest, reward, route  # noqa: F401

QUESTS = [
    quest(
        "diamond_turtle",
        "Automate the Diamonds",
        12,
        3.75,
        item("computercraft:turtle_advanced"),
        after=["diamonds", "miniature/turtle"],
        text=[
                        'Use an advanced turtle, because a blast destroys a normal one. Pu'
            't it in front of the open side of the '
                        'hole, facing it, and put one chest behind the turtle. Leave the o'
            'ther sides of the turtle free, '
            "because the blast reaches a little around it.",
                        'Put a flint and steel, coal blocks and powderbarrels into the che'
            'st. Open the turtle and type '
                        'blast diamonds, or blast diamonds 10 to stop after ten blasts. Th'
            'e diamonds go into the same chest.',
        ],
    ),
    challenge(
        "clad_line",
        "Blasting on Schedule",
        16,
        4.5,
        [check(), item("odd:clad_steel", 32)],
        after=["clad", "diamond_turtle"],
        icon="gtceu:powderbarrel",
        text=[
                        'Problem: the blast wants exact numbers. Too few blocks waste the '
            'powder, and too many waste the metal.',
                        'With a turtle: the diamond blaster does this too. Fill its chest '
            'with aluminium blocks, steel blocks '
            "and powderbarrels and type blast clad.",
                        'Without one: a dropper that holds four and four, a deployer with '
            'the flint and steel, and a water '
            "curtain that carries the blocks out after the smoke is gone.",
                        'The powder is the slow part. Gunpowder comes from the mob farm, s'
            'o link the two before you order '
            "twenty machines.",
        ],
    ),
    # Lightning
    quest(
        "magnetic",
        "Steel That Points North",
        0,
        8.25,
        item("minecraft:lightning_rod"),
        after=["lychee", "lv/motor"],
        subtitle="A storm first, then a coil",
        text=[
                        'Every MV motor takes a magnetic steel rod, and steel is too hard '
            'for a small polarizer. Only an HV polarizer '
                        'can do it. Before that you need a much stronger field, and the fi'
            'rst one comes from the sky.'
        ],
    ),
    route(
        "storm_steel",
        "Wait for the Storm",
        2,
        12.75,
        item("gtceu:magnetic_steel_rod", 16),
        after=["magnetic"],
        text=[
                        'Lightning in a lightning rod magnetizes steel rods that lie next '
            'to it, sixteen for each strike. It '
            "destroys everything else that lies there.",
                        'The site is the same one that charges certus quartz, and the turt'
            'le program is strike steel. It is free, '
                        'and it depends on the weather. One storm can fill a chest, and th'
            'en nothing happens for days.',
        ],
    ),
    route(
        "tesla_steel",
        "Bring Your Own Lightning",
        4,
        11,
        [item("createaddition:tesla_coil"), item("gtceu:magnetic_steel_rod", 4)],
        after=["storm_steel", "steam/crafters"],
        text=[
                        'The Tesla coil needs a magnetic steel rod in its recipe, and the '
            'first one comes from a storm. '
                        'Once you have it, a coil over a belt or a depot magnetizes steel '
            'rods for 8000 FE each, which is '
            "2000 EU. Connect it to a GregTech cable.",
                        'It works in any weather and as fast as you can feed it, but it ta'
            'kes a lot of LV power. Start with one '
            "coil and count your turbines before you build the second.",
        ],
    ),
]

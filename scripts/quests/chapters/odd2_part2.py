from quest_data import challenge, check, gate, item, quest, reward, route  # noqa: F401

QUESTS = [
    quest(
        "kiln",
        "The Clamp Kiln",
        8,
        -0.75,
        [item("minecraft:campfire", 4), item("odd:unfired_coke_bricks", 4)],
        after=["lychee"],
        subtitle="Smoke, not fire",
        text=[
                        'No furnace bakes the bricks of a coke oven. Craft unfired coke br'
            'icks from compressed coke clay, put them '
                        'down as blocks and light a campfire under them. The smoke bakes e'
            'ach block after a while, often about a '
            "minute.",
                        'Smoke passes through two layers of bricks and no more. A kiln the'
            'refore grows wide and never high: a row '
                        'of ten campfires with twenty bricks above it works as well as it '
            'looks.',
        ],
    ),
    gate(
        "coke_bricks",
        "Coke Oven Bricks",
        12,
        -3,
        item("gtceu:coke_oven_bricks", 26),
        after=["kiln"],
        text=[
                        'A coke oven takes 25 blocks of bricks, and its controller takes f'
            'our more. This is your first real batch, '
                        'so lay it out as a wide floor of campfires and bake it in one go.',
                        'Rain puts no campfire out, but water does. Do not stand on them e'
            'ither.',
        ],
    ),
    quest(
        "firebricks",
        "Firebricks",
        10,
        0.75,
        item("gtceu:firebricks", 32),
        after=["kiln", "plate_anvil"],
        text=[
                        'Fireclay is brick dust and clay dust. A compressor presses it, fo'
            'ur pieces make an unfired block, and the '
            "kiln bakes it.",
                        'You need them for the primitive blast furnace now, and for much l'
            'onger than that. Every batch of heating '
                        'coils takes three blocks, and every batch of thermal machine core'
            's takes more. Do not tear the kiln down.',
        ],
    ),
    challenge(
        "kiln_line",
        "A Kiln That Runs Itself",
        22,
        2.25,
        [check(), item("gtceu:firebricks", 64)],
        after=["miniature/turtle"],
        icon="odd:unfired_firebricks",
        text=[
                        'Problem: each brick is ready at its own time. Somebody has to loo'
            'k, take out the baked ones, leave the '
            "raw ones and fill the gaps.",
                        'With a turtle: give it a pickaxe, put it at the end of the row, o'
            'ne block above the bricks, with '
                        'supplies on top of it and a chest below it. Type tend fire 8 for '
            'a row of eight, or tend coke 8.',
                        'With Create: a row of deployers places the bricks, and drills on '
            'a slow gantry take them away. Drills '
                        'cannot tell raw from baked, so let the gantry run only every few '
            'minutes. A block that breaks too early '
                        'drops as an unfired one, and a filter sends it back to the start.',
                        'Long rows beat fast ones. The baking time never changes, so only '
            'more campfires give more bricks.',
        ],
    ),
]

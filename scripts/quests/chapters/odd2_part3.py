from quest_data import challenge, check, gate, item, quest, reward, route  # noqa: F401

QUESTS = [
    quest(
        "mud_clay",
        "Clay from Dirt",
        12,
        -0.75,
        [item("minecraft:mud", 8), item("minecraft:clay_ball", 32)],
        after=["kiln"],
        optional=True,
        text=[
                        'Smoke also dries mud into clay. Dirt in a barrel of water becomes'
            ' mud, and a dry block of clay breaks into '
            "four balls.",
                        'The sieve gives clay too, but not at the rate that a firebrick li'
            'ne eats it. A second row of campfires with '
            "the program tend clay solves this for good.",
        ],
    ),
    # Pools
    gate(
        "pools",
        "Pools",
        8,
        6.75,
        item("gtceu:resin_circuit_board", 4),
        after=["steam/latex", "diamonds", "steam/macerator"],
        subtitle="Everything starts by getting wet",
        text=[
                        'Pour a bucket of latex into a hole and throw wood plates in. Each'
            ' plate soaks for two seconds and comes out '
                        'as a resin circuit board. Every electronic circuit of LV starts h'
            'ere, and nothing else makes the board.',
                        'The plates soak one after the other. Now and then one of them tak'
            'es the last of the latex with it, and the '
            "pool is empty. A bucket lasts for about eight boards.",
                        'Dig the hole one block deep, with a solid floor. Items sink, and '
            'they do not come back from a deep one.',
        ],
    ),
    route(
        "cable_pool",
        "Dipped Cables",
        12,
        9,
        item("gtceu:tin_single_cable", 16),
        after=["pools", "steam/alloy"],
        text=[
                        'Bare tin, copper and red alloy wire comes out of latex as finishe'
            'd cable. A bucket covers about three wires.',
                        'It needs no sulfur, no press and no power. The price is latex, be'
            'cause the same bucket makes more rubber '
            "if you process it.",
        ],
    ),
    route(
        "cable_rubber",
        "Pressed Cables",
        14,
        11.25,
        [item("gtceu:rubber_plate", 16), item("gtceu:tin_single_cable", 16)],
        after=["steam/rubber"],
        text=[
                        'The usual way: a wire and a rubber plate make a cable. An extract'
            'or and an alloy smelter get more rubber '
            "out of the same latex.",
                        'It takes three machines and sulfur. This is the better way for th'
            'ick cables, which no pool can make.',
        ],
    ),
    quest(
        "cables",
        "Wired Up",
        16,
        9.75,
        item("gtceu:red_alloy_single_cable", 8),
        after=["cable_pool", "cable_rubber"],
        any_of=True,
        text=             'Either way works, and most factories end up with both: a pool for'
             ' the thin cables and rubber for everything '
        "else. Red alloy cable goes into the computers of your machines.",
    ),
]

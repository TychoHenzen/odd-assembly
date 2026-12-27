from quest_data import challenge, check, gate, item, quest, reward, route  # noqa: F401

QUESTS = [
    challenge(
        "pool_line",
        "Keep the Pool Full",
        10,
        5.25,
        [check(), item("gtceu:resin_circuit_board", 32)],
        after=["pools", "miniature/turtle"],
        icon="odd:latex_bucket",
        text=[
                        'Problem: nobody knows which board empties the pool. A line that p'
            'ours on a timer wastes latex or runs '
            "dry.",
                        'With a turtle: put it in front of the hole, with supplies and ful'
            'l buckets above it and a chest below '
                        'it. Type dip boards, dip tin, dip copper, dip red_alloy, dip wood'
            ' or dip wafers. It looks at the pool '
            "before each dip.",
                        'With Create: a pump that ends in an open pipe pours a new pool as'
            ' soon as the hole is empty. Drop the '
                        'plates in slowly, and collect them with something that has a filt'
            'er, because a plain hopper '
            "swallows dry plates as well as wet ones.",
                        'Build it with room to grow. The same pool design comes back for c'
            'reosote, for hot metal and for the '
            "photoresist of your first chips.",
        ],
        choice=[reward("odd:latex_bucket", 4), reward("create:mechanical_pump", 2), reward("minecraft:hopper", 8)],
    ),
    quest(
        "treated_wood",
        "Pickled Planks",
        10,
        6.75,
        item("gtceu:treated_wood_planks", 16),
        after=["pools", "steam/coke_oven"],
        optional=True,
        text=             'A pool of creosote turns any planks into treated wood. The coke o'
             'ven makes more creosote than you will ever '
        "burn, so this is a good use for it.",
    ),
    # Blasts
    quest(
        "diamonds",
        "Industrial Diamonds",
        6,
        5.25,
        [item("minecraft:diamond", 4), item("gtceu:powderbarrel")],
        after=["plate_anvil"],
        subtitle="Stand back",
        text=[
                        'An explosion turns coal blocks into diamonds. Two coal blocks giv'
            'e one diamond, and one blast gives at '
            "most four.",
                        'Dig a hole of one block and put obsidian on its other five sides.'
            ' Put a powderbarrel into the hole, '
                        'click it with a flint and steel, throw eight coal blocks in and r'
            'un. TNT works as well.',
        ],
    ),
    gate(
        "clad",
        "Explosion-Clad Steel",
        14,
        5.25,
        item("odd:clad_steel", 12),
        after=["mv/aluminium"],
        text=[
                        'No furnace joins aluminium and steel, but a blast welds them. One'
            ' block of each gives three blocks of clad '
            "steel, and one blast welds at most four pairs.",
                        'Every field that builds forge cores or thermal cores takes ten bl'
            'ocks for its lid and its floor. So a blast '
            "of twelve is just enough for four benders, lathes or furnaces.",
                        'Throw in exactly four blocks of each metal. The blast destroys ev'
            'erything above that.',
        ],
    ),
]

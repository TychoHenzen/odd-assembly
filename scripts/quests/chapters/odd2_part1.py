from quest_data import challenge, check, gate, item, quest, reward, route  # noqa: F401

QUESTS = [
    quest(
        "lychee",
        "Crafting in the World",
        -2.25,
        3,
        item("allthecompressed:gravel_1x"),
        after=["island/logs"],
        shape="gear",
        subtitle="No table, no machine",
        text=[
                        'Many parts of this pack are not made in any machine. Something fa'
            'lls, burns, soaks, drips or explodes, and '
                        'the block or item that was there becomes another one. This chapte'
            'r collects these crafts.',
                        'Each of them is easy to do once by hand and awkward to do a thous'
            'and times. A pattern in a storage '
                        'network cannot do them for you, so every one asks for a small mac'
            'hine of your own design.',
                        'Look up an item in the recipe viewer to see which of these crafts'
            ' makes it.',
        ],
    ),
    quest(
        "ore_anvil",
        "Cracking Stones",
        4,
        3,
        [item("minecraft:anvil"), item("gtceu:crushed_iron_ore", 4)],
        after=["plate_anvil"],
        subtitle="Gravity is free",
        text=[
                        'Put down a block of compressed gravel and let an anvil fall on it'
            '. The gravel breaks into one or two pieces '
            "of crushed ore: iron, copper, tin, sphalerite or lead.",
                        'Compressed crushed andesite, diorite and granite break into other'
            ' ores. Granite is the best one for bronze, '
            "because it gives cassiterite and tetrahedrite.",
                        'A sieve finds about as much metal in the same block and also give'
            's coal, flint and gems. The anvil needs '
                        'no mesh, and the ore is already crushed. It can go straight into '
            'the wash of an encased fan.',
        ],
    ),
    quest(
        "plate_anvil",
        "Eight Plates at a Blow",
        0,
        3,
        [item("gtceu:bronze_block"), item("gtceu:bronze_plate", 16)],
        after=["lychee", "steam/compressor"],
        text=[
                        'An anvil that lands on a block of metal flattens it into eight pl'
            'ates, and one ingot of the nine is lost. A '
                        'hammer in your hand wastes half of the metal. The anvil is made o'
            'f plates itself, so press the first '
            "ones in the steam compressor.",
                        'It works for iron, wrought iron, copper, tin, bronze, steel, lead'
            ', silver, gold and invar. Your first '
                        'bronze and steel machines need plates by the stack. Aluminium pla'
            'tes need an LV bender instead.',
        ],
    ),
    challenge(
        "anvil_line",
        "A Drop Hammer",
        8,
        3,
        check(),
        after=["steam/mechanical_press"],
        icon="create:sticky_mechanical_piston",
        text=[
                        'Problem: the anvil has to go up again after every blow, and a new'
            ' block has to slide in under it.',
                        'With pistons: push the anvil sideways over an open shaft, let it '
            'fall, and lift it back with a second '
                        'piston under the landing place. With a turtle: it digs the anvil '
            'with a pickaxe, places it higher up '
                        'and lets it drop. With Create: a deployer places the block, and a'
            ' funnel collects the plates.',
                        'An anvil that falls gets damaged now and then and breaks in the e'
            'nd. Keep a chest of spares in the loop, '
                        'or the line stops one night without telling you. Tick this quest '
            'when 64 plates came out by themselves.',
        ],
        choice=[reward("minecraft:anvil", 2), reward("create:brass_funnel", 4), reward("minecraft:sticky_piston", 8)],
    ),
    # The clamp kiln
]

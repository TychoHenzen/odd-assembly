from quest_data import challenge, check, gate, item, quest, reward, route  # noqa: F401

QUESTS = [
    gate(
        "magnet_supply",
        "A Supply of Magnets",
        6,
        11,
        item("gtceu:magnetic_steel_rod", 32),
        after=["storm_steel", "tesla_steel"],
        any_of=True,
        text=             'Most MV machines have a motor or two, and pistons, pumps, arms an'
             'd conveyors hide more of them. Set the '
        "supply up now, so that motors never hold you up.",
    ),
    challenge(
        "storm_farm",
        "Harvest a Thunderstorm",
        4,
        12.75,
        check(),
        after=["storm_steel", "ae2/charged_turtle"],
        icon="minecraft:lightning_rod",
        text=[
                        'Storms are rare and short, so the number of rods decides what you'
            ' get out of one. Build a row of sites, '
                        'each with its own turtle, some for steel and some for certus quar'
            'tz.',
                        'Failure: the items lie in the open while they wait. The turtle pi'
            'cks them up every twenty seconds and '
                        'lays them out again, but only while its chunk is loaded. Give eac'
            'h of them a chunk controller.',
                        'Tick this quest when a storm passed over your farm and you were n'
            'ot there.',
        ],
    ),
    # Bigger tables and the MV mechanism
    quest(
        "extended",
        "Bigger Crafting Tables",
        2,
        7.5,
        item("extendedcrafting:basic_table"),
        after=["plate_anvil"],
        text=             'Extended Crafting has tables for recipes that do not fit a normal'
             ' crafting table. The basic table is '
                'a 3x3 grid, and every bigger table is built from the one before i'
        't.',
    ),
    quest(
        "auto_table",
        "Basic Auto Table",
        4,
        9.75,
        item("extendedcrafting:basic_auto_table"),
        after=["extended", "lv/circuit"],
        text=             'An auto table crafts by itself. Give it power, save a recipe in i'
             't, and let pipes or hoppers bring the '
        "items and take the result.",
    ),
    quest(
        "advanced_table",
        "Advanced Crafting Table",
        4,
        8.25,
        item("extendedcrafting:advanced_table"),
        after=["extended", "mv/aluminium"],
        text="The 5x5 table takes a block of aluminium, so it belongs to MV.",
    ),
    quest(
        "advanced_auto_table",
        "Advanced Auto Table",
        6,
        9,
        item("extendedcrafting:advanced_auto_table"),
        after=["advanced_table", "mv/good_circuit"],
        text=             'This is the 5x5 table that crafts by itself. It takes MV circuits'
             '.',
    ),
]

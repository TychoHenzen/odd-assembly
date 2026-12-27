from quest_data import challenge, check, gate, item, quest, reward, route  # noqa: F401

QUESTS = [
    gate(
        "harness",
        "Wiring Harness",
        6,
        7.5,
        item("odd:wiring_harness", 2),
        after=["advanced_table", "create"],
        text=[
                        'The middle of every machine core is a wiring harness: copper cabl'
            'es, rubber plates, small springs, four LV '
            "circuits and one MV mechanism, all in one recipe of 25 cells.",
                        'One harness makes four cores and so four machines. That does not '
            'sound like much until you see that it '
                        'pulls on five of your lines at once. If one of them is weak, you '
            'find out here.',
        ],
    ),
    challenge(
        "harness_line",
        "Feed Twenty-Five Cells",
        8,
        9,
        [check(), item("odd:wiring_harness", 8)],
        after=["harness", "advanced_auto_table"],
        icon="extendedcrafting:advanced_auto_table",
        text=[
                        'Problem: a pattern of nine kinds of things fits a pattern provide'
            'r, and a grid of 25 cells does not '
            "fit a molecular assembler.",
                        'Save the recipe in the auto table. Then a filtered pipe for each '
            'ingredient keeps it fed, and the '
            "table sorts the items into the right cells itself.",
                        'Failure: one ingredient that comes too fast fills every free cell'
            ' and blocks the others. Limit each '
                        'pipe to the amount of one craft, or use a separate buffer chest t'
            'hat releases a whole set at a time.',
        ],
    ),
    quest(
        "create",
        "MV Mechanism",
        4,
        6.75,
        item("odd:mv_mechanism", 4),
        after=["steam/lv_mechanism", "mv/aluminium"],
        text=[
                        'Every MV robot arm, every MV conveyor module and every wiring har'
            'ness takes one MV mechanism.',
                        'Start with an aluminium plate. Deployers add a small aluminium ge'
            'ar, a small aluminium spring and a '
                        'copper cable, and then a press closes it. The part goes through a'
            'll of this twice.',
                        'To automate it, use the line of three deployers and a press from '
            'the LV mechanism. Let the belt bring '
                        'the part back to the first deployer, and let a funnel with a filt'
            'er take the finished mechanisms '
            "off.",
        ],
    ),
]

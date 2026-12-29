from test_checks_shared import check, command, fluid, item, quest, reward, types


def first_chapter():
    return types.SimpleNamespace(
        TITLE="One",
        ICON="a:dirt",
        GROUP="first",
        QUESTS=[
            quest(
                "start",
                "Start",
                0,
                0,
                [item("a:dirt", 8, consume=True), fluid("a:water", 500), check()],
                rewards=[reward("a:stone", 2), command("/say hi {p}")],
                repeat=True,
                cooldown=60,
                choice=[reward("a:stone", 3), reward("a:dirt")],
            ),
            quest("other", "Other", 2, 0, check(), text="T"),
        ],
    )


def second_chapter():
    return types.SimpleNamespace(
        TITLE="Two",
        ICON="a:dirt",
        GROUP="second",
        QUESTS=[
            quest(
                "next", 'The "next" one', 1, 0.5, check(),
                after=["one/start"],
                icon="a:hammer",
                hidden=True,
                text="T",
            ),
            quest(
                "either", "Either", 3, 0, check(),
                text="T",
                after=["one/start", "one/other"],
                any_of=True,
                subtitle="Sub",
                shape="gear",
                size=2,
                optional=True,
            ),
        ],
    )

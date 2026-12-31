"""Serialize the exact datapack commands and required outputs of a fixture."""
import json
import os
from pathlib import Path
import fixture_layout as placement
from site_state import ROOMS


def ground_entry(item, at, *rules):
    """One thing the test must find on the ground, with the rules that follow
    its position in GROUND."""
    entry = {"item": item, "at": at}
    for rule in rules:
        entry.update(rule)
    return entry


def write_plan(group, folder, plan):
    sites, ground = plan
    written = {
        "build": placement.commands(group, sites.commands) + "\nsay ODD_TURTLE_FIXTURE READY " + group,
        "feed": placement.commands(group, sites.later),
        "load": "scoreboard objectives add odd_test dummy\n"
                "execute store result score origin odd_test run odd_test_origin\n"
                f"execute if score origin odd_test matches 1 run forceload add {placement.AREA}\n"
                f"execute if score origin odd_test matches 1 run {ROOMS}forceload add 0 -1024\n"
                "execute if score origin odd_test matches 1 run function odd_test:wait",
        # A new world has to generate the chunks first, and a block cannot be placed before that.
        "wait": "scoreboard players set ready odd_test 0\n"
                "execute if loaded 0 100 0 in compactmachines:compact_world if loaded 0 2 -1024 "
                "run scoreboard players set ready odd_test 1\n"
                "execute if score ready odd_test matches 1 run function odd_test:build\n"
                "execute if score ready odd_test matches 0 run schedule function odd_test:wait 1s",
    }
    for name in ("anvil", "refill", "storm"):
        written[name] = placement.auxiliary(Path(folder) / (name + ".mcfunction"))
    for name, text in written.items():
        with open(os.path.join(folder, name + ".mcfunction"), "w", newline="\n") as file:
            file.write(text + "\n")
    print(json.dumps({"turtles": sites.turtles, "chests": [placement.chest(group, c) for c in sites.chests],
                      "ground": [placement.ground(group, ground_entry(*row)) for row in ground]}))

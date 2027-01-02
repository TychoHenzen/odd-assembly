"""Builds the sites for one group of test-turtles.ps1 and says what to expect there.

    python scripts/test-turtles/sites.py <basic|fields|world> <functions folder of the datapack>

It writes the function "build" and prints JSON: the turtles with their jobs, and what each
chest must hold at the end. The sites of "basic" are in basic.mcfunction. The others come
from the tables below, so that a new field gets its test for free.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import fixture_layout as placement  # noqa: E402,F401 (fixture tests use public placement)
from field_sites import FIELDS as FIELDS, FIELD_NAMES as FIELD_NAMES, fields  # noqa: E402
from site_output import ground_entry as ground_entry, write_plan  # noqa: E402
from site_state import Sites  # noqa: E402
from world_sites import world  # noqa: E402


def basic(sites):
    with open(os.path.join(HERE, "datapack", "data", "odd_test", "functions", "basic.mcfunction")) as file:
        sites.add(file.read())
    # frames never ends by itself, because the test also restarts it halfway.
    sites.turtles = [
        {"id": 901, "jobs": ["frames"], "done": "Field 2 gave"},
        {"id": 902, "jobs": ["diamonds 2"], "done": "end diamonds"},
        {"id": 903, "jobs": ["runes fire 1", "runes air 1", "runes water 1", "runes earth 1"],
         "done": "end runes earth"},
        {"id": 904, "jobs": ["latex 3"], "done": "end latex"}, {"id": 905, "jobs": ["certus 3"], "done": "end certus"},
        {"id": 906, "jobs": ["boundary_guard"], "done": "end boundary_guard"}]
    sites.expect(4008, 104, 4007, ("odd:miniaturized_frame", 8))
    sites.expect(4018, 101, 4001, ("minecraft:diamond", 8))
    sites.expect(4026, 100, 4003, *((f"botania:rune_{kind}", 2) for kind in ("fire", "air", "water", "earth")))
    sites.expect(4026, 100, 4011, ("odd:latex_block", 3))
    sites.expect(4014, 100, 4011, ("ae2:charged_certus_quartz_crystal", 48))


# What the test must find lying on the ground: (item pattern, "x y z") and
# optionally, as a third value, "total" for the exact count of items that the
# pattern matches, "only" for the rule that nothing else lies within the reach,
# and "reach" for the radius in blocks around the point, 3 when it is left out.
# The drops of a falling anvil slide to the north, 1.6 to 3.9 blocks from the
# block that it crushed in 10 measured drops. A reach of 3 around the corner of
# the block lost two of the three anvils in one world run and one in the next,
# so the anvils take 6.
ANVIL = {"reach": 6}
GROUND = {
    "basic": [["gtceu:crushed_\\w+_ore", "4021 100 4011", ANVIL]], "fields": [],
    "world": [["odd:developed_wafer", "4072 101 4003"], ["gtceu:kanthal_ingot", "4078 101 4010"],
              ["gtceu:steel_plate", "4084 100 4006", ANVIL], ["gtceu:crushed_\\w+_ore", "4088 100 4006", ANVIL],
              ["odd:resist_wafer", "4076 101 4003"], ["odd:carbon_sheet", "4082 100 4013", {"total": 8, **ANVIL}],
              ["odd:stone_insulator", "4092 101 4011", {"total": 8, "only": True}]],
}
GROUPS = {"basic": basic, "fields": fields, "world": world}


def main(group, folder):
    sites = Sites()
    GROUPS[group](sites)
    write_plan(group, folder, (sites, GROUND[group]))


if __name__ == "__main__":
    main(*sys.argv[1:])

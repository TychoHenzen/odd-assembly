"""Builds the sites for one group of test-turtles.ps1 and says what to expect there.

    python scripts/test-turtles/sites.py <basic|fields|world> <functions folder of the datapack>

It writes the function "build" and prints JSON: the turtles with their jobs, and what each
chest must hold at the end. The sites of "basic" are in basic.mcfunction. The others come
from the tables below, so that a new field gets its test for free.
"""
import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import fixture_layout as placement  # noqa: E402
from gen_fields import FIELDS  # noqa: E402

CHUNKY = 'LeftUpgrade:"advancedperipherals:chunky_turtle"'
PICKAXE = 'RightUpgrade:"minecraft:diamond_pickaxe"'
PROXY = 'compactcrafting:match_proxy{{field:{{center:{{X:{x},Y:101,Z:{z}}}}}}}'
# The rooms differ only in their middle block, so one of them is enough.
ROOMS = "execute in compactmachines:compact_world run "
SKIPPED_FIELDS = ("miniaturized_frame", "machine_small", "machine_normal", "machine_large", "machine_giant",
                  "machine_maximum")
# Each field site takes 16 blocks from x 4032, so the area of the group grows with every new field.
FIELD_NAMES = [name for name in FIELDS if name not in SKIPPED_FIELDS]
FIELDS_LAST_X = 4032 + 16 * len(FIELD_NAMES) - 1


class Sites:
    def __init__(self):
        self.commands, self.turtles, self.chests, self.next_id = [], [], [], 910
        self.inside = ""  # what goes before each command, to build in another dimension
        self.later = []  # commands for the function "feed", which runs a while after the build

    def add(self, *lines):
        self.commands += [self.inside + line for line in lines]

    def chest(self, x, y, z, items):
        self.add(f"setblock {x} {y} {z} minecraft:chest", *self.fill((x, y, z), items))

    def late_chest(self, at, items):
        """A chest whose items arrive only when the function "feed" runs."""
        self.add("setblock {} {} {} minecraft:chest".format(*at))
        self.later += [self.inside + line for line in self.fill(at, items)]

    @staticmethod
    def fill(at, items):
        lines, slot = [], 0
        for item, count in items:
            while count > 0:
                lines.append("item replace block {} {} {} container.{} with {} {}".format(
                    *at, slot, item, min(count, 64)))
                count, slot = count - 64, slot + 1
        return lines

    def turtle(self, x, y, z, jobs, advanced=False, pickaxe=False):
        kind = "advanced" if advanced else "normal"
        tools = CHUNKY + ("," + PICKAXE if pickaxe else "")
        block = f"computercraft:turtle_{kind}[facing=south]{{ComputerId:{self.next_id},On:1b,{tools}}}"
        self.add(f"setblock {x} {y} {z} {block}")
        self.turtles.append({"id": self.next_id, "jobs": jobs, "done": f"end {jobs[-1]}"})
        self.next_id += 1

    def expect(self, x, y, z, *wants, path="Items"):
        """What the container at x y z must hold. path is the NBT list to read: Items for a chest."""
        self.chests.append({"inside": self.inside, "at": f"{x} {y} {z}", "path": path,
                            "wants": [{"item": item, "count": count} for item, count in wants]})


def field_site(sites, x, z, name, batches=1):
    """One field with its middle at x 101 z."""
    field = FIELDS[name]
    size = len(field["layers"])
    radius = size + 1
    height = 103 + size // 2
    projector = {3: "small", 5: "medium"}[size]
    half = size // 2
    floor = 100 - half
    sites.add(f"fill {x - half} {floor} {z - half} {x + half} {floor} {z + half} minecraft:stone")
    sites.add(f"setblock {x} 101 {z - radius} compactcrafting:field_projector[facing=south,field=inactive]",
              f"setblock {x} 101 {z + radius} compactcrafting:field_projector[facing=north,field=inactive]",
              f"setblock {x - radius} 101 {z} compactcrafting:field_projector[facing=east,field=inactive]",
              f"setblock {x + radius} 101 {z} compactcrafting:field_projector[facing=west,field={projector}]")
    marks = "".join(row for layer in field["layers"] for row in layer)
    supplies = [("minecraft:coal", 16 * batches), (field["catalyst"], 4 * batches)]
    supplies += [(block, marks.count(mark) * batches) for mark, block in field["blocks"].items()]
    sites.chest(x, height, z + 1, supplies)
    sites.chest(x, height, z - 1, [])
    sites.turtle(x, height, z, [f"field {name} {batches}"])
    sites.add(f"item replace block {x} {height} {z} container.15 with {PROXY.format(x=x, z=z)} 1")
    product, count = field["output"]
    sites.expect(x, height, z - 1, (product, count * batches))


def row_site(sites, x, z, kind, raw, products, under=None, over=()):
    """A row of four blocks that the program "tend" looks after."""
    sites.chest(x, 102, z, [("minecraft:coal", 8), (raw, 16)])
    sites.chest(x, 100, z, [])
    if under:
        sites.add(f"fill {x} 100 {z + 1} {x} 100 {z + 4} {under}")
        height = 101
    else:
        height = 101
        sites.add(f"fill {x} 100 {z + 1} {x} 100 {z + 4} minecraft:stone")
    for block, up in over:
        sites.add(f"fill {x} {height + up} {z + 1} {x} {height + up} {z + 4} {block}")
    # The turtle stands one block higher than the row, so its chests move up with it.
    sites.add(f"clone {x} 102 {z} {x} 102 {z} {x} 103 {z}", f"clone {x} 100 {z} {x} 100 {z} {x} 101 {z}")
    sites.turtle(x, 102, z, [f"tend {kind} 4 6"], pickaxe=True)
    sites.expect(x, 101, z, *products)


def dip_site(sites, x, y, z, kind, item, pool, product):
    sites.add(f"fill {x - 1} {y - 1} {z} {x + 1} {y + 1} {z + 2} minecraft:stone",
              f"setblock {x} {y} {z + 1} minecraft:air")
    sites.chest(x, y + 1, z, [(item, 16)] + [(pool + "_bucket", 1)] * 14)
    sites.chest(x, y - 1, z, [])
    sites.turtle(x, y, z, [f"dip {kind} 16"])
    sites.expect(x, y - 1, z, (product, 16))


def chisel_site(sites, x, z):
    """A mechanical chisel on the floor, driven by a creative motor, with its
    filter on the stone insulator. 8 smooth stone fall on it, and it must make
    8 insulators and nothing else."""
    sites.add(f"setblock {x} 100 {z} rechiseledcreate:mechanical_chisel[facing=up,axis_along_first=false]",
              f"setblock {x} 100 {z - 1} create:creative_motor[facing=south]",
              f'data merge block {x} 100 {z} {{Filter:{{id:"odd:stone_insulator",Count:1b}}}}',
              f'summon minecraft:item {x}.5 102 {z}.5 {{Item:{{id:"minecraft:smooth_stone",Count:8b}}}}')


def fields(sites):
    placement.clear(sites, (4032, FIELDS_LAST_X), (96, 106, 97))
    for index, name in enumerate(FIELD_NAMES):
        field_site(sites, 4040 + 16 * index, 4008, name, batches={"ev_motor_core": 2}.get(name, 1))


def station_site(sites, x, z):
    """The three stations that a player can automate on the floor. A hopper feeds a smoker and a
    blast furnace and a hopper below takes the part out, and a turtle on a lit campfire bakes
    charcoal dust. Each one stands on its own from x to x + 8."""
    for at, block, item, product in ((x, "smoker", "gtceu:wood_dust", "odd:smoked_sawdust"),
                                     (x + 4, "blast_furnace", "gtceu:aluminium_rod", "odd:tempered_rod")):
        sites.chest(at, 103, z, [(item, 4)])
        sites.add(f"setblock {at} 102 {z} minecraft:hopper[facing=down]",
                  f"setblock {at} 101 {z} minecraft:{block}[facing=south]",
                  f"item replace block {at} 101 {z} container.1 with minecraft:coal 4",
                  f"setblock {at} 100 {z} minecraft:hopper[facing=down]")
        sites.chest(at, 99, z, [])
        sites.expect(at, 99, z, (product, 4))
    # Enclose the space above the fire so slugs cannot pop over the fire's side walls.
    sites.add(f"fill {x + 7} 100 {z - 1} {x + 9} 100 {z + 1} minecraft:stone",
              f"fill {x + 7} 101 {z - 1} {x + 9} 102 {z - 1} minecraft:glass",
              f"fill {x + 7} 101 {z + 1} {x + 9} 102 {z + 1} minecraft:glass",
              f"fill {x + 7} 101 {z} {x + 7} 102 {z} minecraft:glass",
              f"fill {x + 9} 101 {z} {x + 9} 102 {z} minecraft:glass",
              f"setblock {x + 8} 100 {z} minecraft:campfire[lit=true]")
    sites.chest(x + 8, 102, z, [("gtceu:charcoal_dust", 4)])
    sites.turtle(x + 8, 101, z, ["bake 4"])
    sites.expect(x + 8, 102, z, ("odd:carbon_slug", 4))


SMITHING_PATTERN = (
    '{template:{id:"gtceu:steel_bolt"},base:{id:"gtceu:aluminium_rod"},'
    'addition:{id:"gtceu:aluminium_plate"},out:{id:"odd:forged_plunger"},substitute:0b,'
    'recipe:"odd:smithing/forged_plunger"}')
# The interface keeps 4 plungers in stock, and its crafting card asks the network for them.
SMITHING_INTERFACE = ('ae2:interface{config:[{"#c":"ae2:i",id:"odd:forged_plunger","#":4L}],'
                      'upgrades:[{Slot:0,id:"ae2:crafting_card",Count:1b}]}')


def smithing_site(sites, x, z):
    """The forged plunger on a small ME network, because a smithing table has no inventory. A hopper
    feeds a chest of bolts, rods and plates through an interface into the network. The interface asks
    the one crafting storage for 4 plungers, the pattern provider pushes the inputs into the molecular
    assembler, and the plungers arrive in the interface. No player is near it."""
    # The chest is filled after the network has formed, because an interface without a network keeps
    # what a hopper gives it.
    sites.late_chest((x, 104, z), [("gtceu:steel_bolt", 4), ("gtceu:aluminium_rod", 4), ("gtceu:aluminium_plate", 4)])
    sites.add("schedule function odd_test:feed 10s")
    provider = ('{patterns:[{Slot:0,id:"ae2:smithing_table_pattern",Count:1b,tag:' + SMITHING_PATTERN + '}]}')
    sites.add(f"setblock {x} 103 {z} minecraft:hopper[facing=down]",
              f"setblock {x} 102 {z} {SMITHING_INTERFACE}",
              # The provider pushes only toward the assembler, never back into the interface.
              f"setblock {x + 1} 102 {z} ae2:pattern_provider[push_direction=east]{provider}",
              f"setblock {x + 2} 102 {z} ae2:molecular_assembler",
              f'setblock {x + 1} 103 {z} ae2:drive{{inv:{{item0:{{id:"ae2:item_storage_cell_1k",Count:1b}}}}}}',
              f"setblock {x + 2} 103 {z} ae2:creative_energy_cell",
              f"setblock {x + 1} 101 {z} ae2:1k_crafting_storage")
    # The plungers stay in the interface, whose storage holds the stock, because a hopper below an interface
    # takes everything that the network holds. Only the assembler can have made them.
    sites.expect(x, 102, z, ("odd:forged_plunger", 4), path="storage")


# A fully charged manipulator holds 200000 AE.
MANIPULATOR = 'ae2:entropy_manipulator{internalCurrentPower:200000.0d}'


def ae2_sites(sites, x, z):
    """AE2's three forms, each in its own place from x to x + 8. A hopper feeds a charger that sits
    against a creative energy cell, and another hopper takes the charged redstone out. A turtle over a
    pit of water drops a charged certus crystal, a redstone dust and a nether quartz in, and picks the
    fluix up. A turtle with a pickaxe heats blocks of sky stone with a charged entropy manipulator."""
    sites.chest(x, 106, z, [("minecraft:redstone", 4)])
    sites.add(f"setblock {x} 105 {z} minecraft:hopper[facing=down]", f"setblock {x} 104 {z} ae2:charger",
              f"setblock {x + 1} 104 {z} ae2:creative_energy_cell",
              f"setblock {x} 103 {z} minecraft:hopper[facing=down]")
    sites.chest(x, 102, z, [])
    sites.expect(x, 102, z, ("appflux:charged_redstone", 4))
    # The water sits in a pit of stone, so that no current carries the items away.
    sites.add(f"fill {x + 3} 102 {z - 1} {x + 5} 103 {z + 1} minecraft:stone",
              f"setblock {x + 4} 103 {z} minecraft:water")
    sites.chest(x + 4, 105, z, [("ae2:charged_certus_quartz_crystal", 4), ("minecraft:redstone", 4),
                                ("minecraft:quartz", 4)])
    sites.turtle(x + 4, 104, z, ["soak 4"])
    sites.expect(x + 4, 105, z, ("ae2:fluix_crystal", 8))
    sites.chest(x + 8, 105, z, [(MANIPULATOR, 1), ("ae2:sky_stone_block", 4)])
    sites.turtle(x + 8, 104, z, ["heat 4"], pickaxe=True)
    sites.expect(x + 8, 105, z, ("ae2:smooth_sky_stone_block", 4))


def world(sites):
    placement.clear(sites, (4032, 4095), (98, 112, 99))
    sites.add("gamerule randomTickSpeed 200",
              "gamerule doDaylightCycle false", "time set midnight", "weather clear")
    fire = "minecraft:campfire[lit=true]"
    row_site(sites, 4034, 4002, "coke", "odd:unfired_coke_bricks", [("gtceu:coke_oven_bricks", 4)], under=fire)
    row_site(sites, 4037, 4002, "fire", "odd:unfired_firebricks", [("gtceu:firebricks", 4)], under=fire)
    row_site(sites, 4040, 4002, "clay", "minecraft:mud", [("minecraft:clay_ball", 16)], under=fire)
    row_site(sites, 4043, 4002, "crystals", "odd:crystal_bed", [("odd:silicon_seed", 4)], over=(
        ("minecraft:stone", 4), ("minecraft:pointed_dripstone[vertical_direction=down,thickness=tip]", 3)))
    # The water above the stone, inside a glass rim.
    sites.add("fill 4042 106 4002 4044 106 4007 minecraft:glass", "fill 4043 106 4003 4043 106 4006 minecraft:water")
    for index, job in enumerate((
            ("boards", "gtceu:wood_plate", "odd:latex", "gtceu:resin_circuit_board"),
            ("tin", "gtceu:tin_single_wire", "odd:latex", "gtceu:tin_single_cable"),
            ("wood", "minecraft:oak_planks", "gtceu:creosote", "gtceu:treated_wood_planks"),
            ("wafers", "gtceu:silicon_wafer", "odd:photoresist", "odd:resist_wafer"))):
        dip_site(sites, 4049 + 4 * index, 101, 4002, *job)

    # The blast needs an advanced turtle.
    sites.add("fill 4065 100 4003 4067 102 4004 minecraft:obsidian", "setblock 4066 101 4003 minecraft:air")
    sites.chest(4066, 101, 4001, [("gtceu:aluminium_block", 4), ("gtceu:steel_block", 4), ("gtceu:powderbarrel", 1),
                                  ("minecraft:flint_and_steel", 1)])
    sites.turtle(4066, 101, 4002, ["blast clad 1"], advanced=True)
    sites.expect(4066, 101, 4001, ("odd:clad_steel", 12))

    # Wafers develop at midnight over a glowstone floor. The glass keeps the products from popping out.
    sites.add("fill 4071 100 4002 4073 101 4004 minecraft:glowstone", "setblock 4072 101 4003 minecraft:water", "setblock 4072 102 4003 minecraft:glass",
              'summon minecraft:item 4072.5 101.5 4003.5 {Item:{id:"odd:resist_wafer",Count:8b},NoGravity:1b}')
    # Dark water must not develop anything.
    sites.add("fill 4075 100 4002 4077 102 4004 minecraft:stone", "setblock 4076 101 4003 minecraft:water",
              'summon minecraft:item 4076.5 101.5 4003.5 {Item:{id:"odd:resist_wafer",Count:8b},NoGravity:1b}')
    # A hot ingot cools in water.
    sites.add("fill 4077 100 4009 4079 101 4011 minecraft:stone", "setblock 4078 101 4010 minecraft:water",
              "setblock 4078 102 4010 minecraft:glass",
              'summon minecraft:item 4078.5 101.5 4010.5 {Item:{id:"gtceu:hot_kanthal_ingot",Count:2b},NoGravity:1b}')
    # Anvils flatten a block and crack another.
    for x, block in ((4084, "gtceu:steel_block"), (4088, "odd:compressed_crushed_diorite")):
        sites.add(f"setblock {x} 100 4006 {block}",
                  f'summon minecraft:falling_block {x}.5 104 4006.5 {{BlockState:{{Name:"minecraft:anvil"}},Time:1}}')
    # An anvil flattens a coal block into the carbon sheets of an MV casing.
    sites.add("setblock 4082 100 4013 minecraft:coal_block",
              'summon minecraft:falling_block 4082.5 104 4013.5 {BlockState:{Name:"minecraft:anvil"},Time:1}')
    # Lightning magnetizes steel.
    sites.add("fill 4085 100 4009 4087 100 4010 minecraft:stone", "fill 4085 101 4007 4087 101 4010 minecraft:glass",
              "fill 4086 101 4008 4086 101 4009 minecraft:air", "setblock 4086 100 4009 minecraft:lightning_rod")
    sites.chest(4086, 100, 4007, [("gtceu:steel_rod", 16), ("minecraft:coal", 1)])
    sites.turtle(4086, 100, 4008, ["strike steel 1"])
    sites.expect(4086, 100, 4007, ("gtceu:magnetic_steel_rod", 16))
    sites.add("schedule function odd_test:storm 22s")
    chisel_site(sites, 4092, 4011)
    station_site(sites, 4034, 4012)
    smithing_site(sites, 4050, 4013)
    ae2_sites(sites, 4054, 4013)
    room(sites)


def room(sites):
    """The chunk controller has to keep a Compact Machines room running too, because a room is
    never larger than its chunk. The command odd_test_room made this one. It is empty from
    4 1 -1020 to 12 9 -1012."""
    sites.inside = ROOMS
    sites.add("fill 4 1 -1020 12 9 -1012 minecraft:air")
    dip_site(sites, 8, 2, -1017, "tin", "gtceu:tin_single_wire", "odd:latex", "gtceu:tin_single_cable")
    sites.inside = ""


def basic(sites):
    with open(os.path.join(HERE, "datapack", "data", "odd_test", "functions", "basic.mcfunction")) as file:
        sites.add(file.read())
    # frames never ends by itself, because the test also restarts it halfway.
    sites.turtles = [
        {"id": 901, "jobs": ["frames"], "done": "Field 2 gave"}, {"id": 902, "jobs": ["diamonds 2"], "done": "end diamonds"},
        {"id": 903, "jobs": ["runes fire 1", "runes air 1", "runes water 1", "runes earth 1"], "done": "end runes earth"},
        {"id": 904, "jobs": ["latex 3"], "done": "end latex"}, {"id": 905, "jobs": ["certus 3"], "done": "end certus"}]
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
    "basic": [["gtceu:crushed_\\w+_ore", "4021 100 4011"]], "fields": [],
    "world": [["odd:developed_wafer", "4072 101 4003"], ["gtceu:kanthal_ingot", "4078 101 4010"],
              ["gtceu:steel_plate", "4084 100 4006", ANVIL], ["gtceu:crushed_\\w+_ore", "4088 100 4006", ANVIL],
              ["odd:resist_wafer", "4076 101 4003"], ["odd:carbon_sheet", "4082 100 4013", {"total": 8, **ANVIL}],
              ["odd:stone_insulator", "4092 101 4011", {"total": 8, "only": True}]],
}
GROUPS = {"basic": basic, "fields": fields, "world": world}


def ground_entry(item, at, *rules):
    """One thing the test must find on the ground, with the rules that follow
    its position in GROUND."""
    entry = {"item": item, "at": at}
    for rule in rules:
        entry.update(rule)
    return entry


def main(group, folder):
    build = GROUPS[group]
    sites = Sites()
    build(sites)
    written = {
        "build": placement.commands(group, sites.commands),
        "feed": placement.commands(group, sites.later),
        "load": "scoreboard objectives add odd_test dummy\n"
                "execute store success score origin odd_test run odd_test_origin\n"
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
                      "ground": [placement.ground(group, ground_entry(*row)) for row in GROUND[group]]}))


if __name__ == "__main__":
    main(*sys.argv[1:])

"""The World fixture, in ordered construction phases."""
import fixture_layout as placement
from site_state import ROOMS
from world_stations import chisel_site, dip_site, row_site, station_site
from world_crafting import ae2_sites, smithing_site


def prepare_world(sites):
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


def world_events(sites):
    # The blast needs an advanced turtle.
    sites.add("fill 4065 100 4003 4067 102 4004 minecraft:obsidian", "setblock 4066 101 4003 minecraft:air")
    sites.chest(4066, 101, 4001, [("gtceu:aluminium_block", 4), ("gtceu:steel_block", 4), ("gtceu:powderbarrel", 1),
                                  ("minecraft:flint_and_steel", 1)])
    sites.turtle(4066, 101, 4002, ["blast clad 1"], advanced=True)
    sites.expect(4066, 101, 4001, ("odd:clad_steel", 12))

    # Wafers develop at midnight over a glowstone floor. The glass keeps the products from popping out.
    sites.add("fill 4071 100 4002 4073 101 4004 minecraft:glowstone",
              "setblock 4072 101 4003 minecraft:water", "setblock 4072 102 4003 minecraft:glass",
              'summon minecraft:item 4072.5 101.5 4003.5 {Item:{id:"odd:resist_wafer",Count:8b},NoGravity:1b}')
    # Dark water must not develop anything.
    sites.add("fill 4075 100 4002 4077 102 4004 minecraft:stone", "setblock 4076 101 4003 minecraft:water",
              'summon minecraft:item 4076.5 101.5 4003.5 {Item:{id:"odd:resist_wafer",Count:8b},NoGravity:1b}')
    # A hot ingot cools in water.
    sites.add("fill 4077 100 4009 4079 101 4011 minecraft:stone", "setblock 4078 101 4010 minecraft:water",
              "setblock 4078 102 4010 minecraft:glass",
              'summon minecraft:item 4078.5 101.5 4010.5 {Item:{id:"gtceu:hot_kanthal_ingot",Count:2b},NoGravity:1b}')


def world_anvil_and_storm(sites):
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


def world(sites):
    prepare_world(sites)
    world_events(sites)
    world_anvil_and_storm(sites)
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

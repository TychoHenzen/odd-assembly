"""World-process turtle stations."""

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
              f"fill {x + 7} 103 {z - 1} {x + 9} 103 {z + 1} minecraft:glass",
              f"setblock {x + 8} 100 {z} minecraft:campfire[lit=true]")
    sites.chest(x + 8, 102, z, [("gtceu:charcoal_dust", 4)])
    sites.turtle(x + 8, 101, z, ["bake 4"])
    sites.expect(x + 8, 102, z, ("odd:carbon_slug", 4))

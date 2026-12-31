"""World crafting and AE2 test stations."""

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

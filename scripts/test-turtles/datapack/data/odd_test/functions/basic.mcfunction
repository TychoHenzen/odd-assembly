# Builds one site per turtle program.
fill 4000 98 4000 4031 110 4015 minecraft:air
kill @e[type=minecraft:item]
fill 4000 99 4000 4031 99 4015 minecraft:stone

# frames: the field stands on y=99, and its middle is 4008 101 4008.
setblock 4008 101 4004 compactcrafting:field_projector[facing=south,field=inactive]
setblock 4008 101 4012 compactcrafting:field_projector[facing=north,field=inactive]
setblock 4004 101 4008 compactcrafting:field_projector[facing=east,field=inactive]
setblock 4012 101 4008 compactcrafting:field_projector[facing=west,field=small]
setblock 4008 104 4009 minecraft:chest
item replace block 4008 104 4009 container.0 with minecraft:coal 16
item replace block 4008 104 4009 container.1 with gtceu:steel_frame 64
item replace block 4008 104 4009 container.2 with gtceu:steel_frame 64
item replace block 4008 104 4009 container.3 with gtceu:steel_frame 64
item replace block 4008 104 4009 container.4 with minecraft:ender_pearl 8
item replace block 4008 104 4009 container.5 with minecraft:redstone_block 8
setblock 4008 104 4007 minecraft:chest
setblock 4008 104 4008 computercraft:turtle_normal[facing=south]{ComputerId:901,On:1b,LeftUpgrade:"advancedperipherals:chunky_turtle"}
# The startup program puts the linked proxy on top of the turtle.
item replace block 4008 104 4008 container.15 with compactcrafting:match_proxy{field:{center:{X:4008,Y:101,Z:4008}}} 1

# diamonds: a hole in obsidian in front of an advanced turtle.
fill 4017 100 4003 4019 102 4004 minecraft:obsidian
setblock 4018 101 4003 minecraft:air
setblock 4018 101 4001 minecraft:chest
item replace block 4018 101 4001 container.0 with minecraft:coal_block 16
item replace block 4018 101 4001 container.1 with gtceu:powderbarrel 1
item replace block 4018 101 4001 container.2 with minecraft:tnt 1
item replace block 4018 101 4001 container.26 with minecraft:flint_and_steel 1
setblock 4018 101 4002 computercraft:turtle_advanced[facing=south]{ComputerId:902,On:1b,LeftUpgrade:"advancedperipherals:chunky_turtle"}

# runes: the function mana takes the place of a mana spreader.
setblock 4026 100 4004 minecraft:stone
setblock 4026 101 4004 botania:runic_altar
fill 4025 102 4004 4027 102 4005 minecraft:glass
setblock 4026 102 4004 minecraft:air
setblock 4026 103 4004 minecraft:glass
setblock 4026 102 4003 minecraft:chest
item replace block 4026 102 4003 container.0 with botania:mana_powder 4
item replace block 4026 102 4003 container.1 with botania:manasteel_ingot 4
item replace block 4026 102 4003 container.2 with botania:livingrock 4
item replace block 4026 102 4003 container.3 with minecraft:nether_brick 1
item replace block 4026 102 4003 container.4 with minecraft:gunpowder 1
item replace block 4026 102 4003 container.5 with minecraft:nether_wart 1
item replace block 4026 102 4003 container.6 with minecraft:red_carpet 1
item replace block 4026 102 4003 container.7 with minecraft:feather 1
item replace block 4026 102 4003 container.8 with minecraft:string 1
item replace block 4026 102 4003 container.9 with minecraft:bone_meal 1
item replace block 4026 102 4003 container.10 with minecraft:sugar_cane 1
item replace block 4026 102 4003 container.11 with minecraft:fishing_rod 1
item replace block 4026 102 4003 container.12 with minecraft:stone 1
item replace block 4026 102 4003 container.13 with minecraft:coal_block 1
item replace block 4026 102 4003 container.14 with minecraft:brown_mushroom 1
item replace block 4026 102 4003 container.15 with botania:twig_wand 1
setblock 4026 100 4003 minecraft:chest
setblock 4026 101 4003 computercraft:turtle_normal[facing=south]{ComputerId:903,On:1b,LeftUpgrade:"advancedperipherals:chunky_turtle"}

# latex: a tap on a jungle log with its bucket below, and a barrel on the turtle's left.
setblock 4026 102 4013 minecraft:jungle_log
setblock 4026 101 4012 treetap:sap_collector[facing=north]
setblock 4026 102 4012 treetap:tap[facing=north]
setblock 4027 101 4011 exnihilosequentia:oak_barrel
setblock 4026 102 4011 minecraft:chest
item replace block 4026 102 4011 container.0 with minecraft:bucket 2
item replace block 4026 102 4011 container.1 with gtceu:tiny_sulfur_dust 8
setblock 4026 100 4011 minecraft:chest
setblock 4026 101 4011 computercraft:turtle_normal[facing=south]{ComputerId:904,On:1b,LeftUpgrade:"advancedperipherals:chunky_turtle"}

# certus: a lightning rod in a pit, and the function storm takes the place of a thunderstorm.
fill 4013 100 4013 4015 100 4014 minecraft:stone
fill 4013 101 4011 4015 101 4014 minecraft:glass
fill 4014 101 4012 4014 101 4013 minecraft:air
setblock 4014 100 4013 minecraft:lightning_rod
setblock 4014 100 4011 minecraft:chest
item replace block 4014 100 4011 container.0 with gtceu:certus_quartz_gem 48
item replace block 4014 100 4011 container.1 with minecraft:coal 1
setblock 4014 100 4012 computercraft:turtle_normal[facing=south]{ComputerId:905,On:1b,LeftUpgrade:"advancedperipherals:chunky_turtle"}

# Probe the production guard with both targets loaded, empty and equally supported.
setblock 4032 100 4000 minecraft:stone
setblock 4031 100 4001 minecraft:stone
setblock 4032 101 4000 minecraft:air
setblock 4031 101 4001 minecraft:air
setblock 4031 101 4000 computercraft:turtle_normal[facing=east]{ComputerId:906,On:1b,LeftUpgrade:"advancedperipherals:chunky_turtle"}
item replace block 4031 101 4000 container.0 with minecraft:cobblestone 2

schedule function odd_test:storm 22s
schedule function odd_test:refill 10s

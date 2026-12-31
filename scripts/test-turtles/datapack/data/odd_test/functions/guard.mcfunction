# Probe the production guard with both targets loaded, empty and equally supported.
setblock 4032 100 4000 minecraft:stone
setblock 4031 100 4001 minecraft:stone
setblock 4032 101 4000 minecraft:air
setblock 4031 101 4001 minecraft:air
setblock 4031 101 4000 computercraft:turtle_normal[facing=east]{ComputerId:906,On:1b,LeftUpgrade:"advancedperipherals:chunky_turtle"}
item replace block 4031 101 4000 container.0 with minecraft:cobblestone 2
say ODD_TURTLE_GUARD READY

# Drops an anvil on compressed gravel. The crushed ore stays on the ground there.
setblock 4021 100 4011 allthecompressed:gravel_1x
summon minecraft:falling_block 4021.5 104 4011.5 {BlockState:{Name:"minecraft:anvil"},Time:1}

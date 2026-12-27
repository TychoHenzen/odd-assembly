# Strike only after the turtle drops the steel rods, then keep checking until it collects them.
execute if block 4086 100 4009 minecraft:lightning_rod if entity @e[type=minecraft:item,x=4086,y=100,z=4009,distance=..2,nbt={Item:{id:"gtceu:steel_rod"}}] run summon minecraft:lightning_bolt 4086.5 101 4009.5
schedule function odd_test:storm 1s

# Strike only once raw items arrive; a second strike would destroy the products.
execute if block 4014 100 4013 minecraft:lightning_rod if entity @e[type=minecraft:item,x=4014,y=100,z=4013,distance=..2,nbt={Item:{id:"gtceu:certus_quartz_gem"}}] run summon minecraft:lightning_bolt 4014.5 101 4013.5
execute if block 4086 100 4009 minecraft:lightning_rod if entity @e[type=minecraft:item,x=4086,y=100,z=4009,distance=..2,nbt={Item:{id:"gtceu:steel_rod"}}] run summon minecraft:lightning_bolt 4086.5 101 4009.5
schedule function odd_test:storm 1s

# Longer apart than the 20 seconds that the items lie there, because a second strike destroys them.
execute if block 4014 100 4013 minecraft:lightning_rod run summon minecraft:lightning_bolt 4014.5 101 4013.5
execute if block 4086 100 4009 minecraft:lightning_rod run summon minecraft:lightning_bolt 4086.5 101 4009.5
schedule function odd_test:storm 22s

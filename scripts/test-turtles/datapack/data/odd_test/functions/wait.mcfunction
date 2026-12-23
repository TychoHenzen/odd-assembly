# A new world has to generate the two chunks first, and a block cannot be placed before that.
execute if loaded 4000 100 4000 if loaded 4016 100 4000 run function odd_test:build
execute unless loaded 4000 100 4000 run schedule function odd_test:wait 1s
execute if loaded 4000 100 4000 unless loaded 4016 100 4000 run schedule function odd_test:wait 1s

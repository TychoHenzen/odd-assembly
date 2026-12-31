# Stage only the original boundary probe, not the starter fixtures.
execute if score guard_stage odd_test matches 1 run forceload add 4031 4000 4032 4001
execute if score guard_stage odd_test matches 1 run function odd_test:guard_wait

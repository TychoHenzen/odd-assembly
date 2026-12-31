# Load both original staged-edge chunks before any placement probe.
scoreboard players set guard_ready odd_test 0
execute if score guard_stage odd_test matches 1 if loaded 4031 101 4000 if loaded 4032 101 4000 run scoreboard players set guard_ready odd_test 1
execute if score guard_ready odd_test matches 1 run function odd_test:guard
execute if score guard_stage odd_test matches 1 if score guard_ready odd_test matches 0 run schedule function odd_test:guard_wait 1s

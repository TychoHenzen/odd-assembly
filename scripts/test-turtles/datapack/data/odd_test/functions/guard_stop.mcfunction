# Cancel pending construction before restoring the actual saved boundary state.
scoreboard players set guard_ready odd_test 0
schedule clear odd_test:guard_wait

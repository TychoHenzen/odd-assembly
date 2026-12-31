from quest_data import gate

TITLE = "10. EV Factory"
ICON = "gtceu:hot_titanium_ingot"
GROUP = "milestone2"

QUESTS = [
    gate("factory_online", "Network-Fed EV Production", 0, 0,
         {"type": "custom"},
         after=[
             "ev/ev_hull", "ev/ev_motor_core", "ev/ev_motor", "ev/ev_mechanism", "ev/ev_casing",
             "ev/void_miner", "ev/platinum_group_sludge", "ev/terrasteel", "ev/imbued_slates",
             "ev/epoxy_board", "ev/printed_epoxy_board", "ev/emitters_and_sensors",
             "ev/elite_table", "ev/assembly_line", "ev/cleanroom", "ev_network/me_ports",
             "ae2_ev/cell_64k", "ae2_ev/assembler_matrix", "ae2_ev/singularity",
             "shop_ev/buy_gtceu_raw_tungstate",
         ],
         text=["Open your formed Electric Blast Furnace before loading the batch. Connect its four GregTech ME ports "
               "to one active network. Configure the input bus for 4 titanium trifluoride dust and the input hatch "
               "for 3000 mB hydrogen, then put those ingredients in ME storage.",
               "Leave space for both outputs. The milestone records the batch when its ports return 1 hot titanium "
               "ingot and 3000 mB hydrofluoric acid to the same network."]),
]

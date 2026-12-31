from quest_data import check, gate

TITLE = "10. EV Factory"
ICON = "gtceu:hot_titanium_ingot"
GROUP = "milestone2"

QUESTS = [
    gate("factory_online", "Network-Fed EV Production", 0, 0,
         check(),
         after=[
             "ev/ev_hull", "ev/ev_motor_core", "ev/ev_motor", "ev/ev_mechanism", "ev/ev_casing",
             "ev/void_miner", "ev/platinum_group_sludge", "ev/terrasteel", "ev/imbued_slates",
             "ev/epoxy_board", "ev/printed_epoxy_board", "ev/emitters_and_sensors",
             "ev/elite_table", "ev/assembly_line", "ev/cleanroom", "ev_network/me_ports",
             "ae2_ev/cell_64k", "ae2_ev/assembler_matrix", "ae2_ev/singularity",
             "shop_ev/buy_gtceu_raw_tungstate",
         ],
         text=["In an Electric Blast Furnace, the titanium trifluoride recipe takes titanium trifluoride dust and "
               "hydrogen, then returns a hot titanium ingot and hydrofluoric acid. Encode it as a processing pattern "
               "and run the furnace with GregTech ME input and output buses and hatches connected to the AE2 network.",
               "Take the hot titanium ingot from the network terminal after the batch. This confirms the item output "
               "was banked; the hydrofluoric acid should be available on the network as well."]),
]

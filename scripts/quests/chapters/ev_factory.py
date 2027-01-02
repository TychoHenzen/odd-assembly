from quest_data import gate, quest

TITLE = "10. EV Factory"
ICON = "gtceu:electric_blast_furnace"
GROUP = "milestone2"
LINEAR = True

QUESTS = [
    quest("titanium_exchange", "Titanium Exchange", -2, 0,
          {"type": "custom"}, after="ev/void_miner", icon="gtceu:raw_tungstate",
          text="Pay one titanium coin and claim four raw tungstate in the Extreme Voltage shop. "
               "The first successful claim permanently records this purchase for your team."),
    gate("factory_online", "Network-Fed EV Production", 0, 0,
         {"type": "custom"},
         after=[
             "ev/ev_hull", "ev/ev_motor_core", "ev/ev_motor", "ev/ev_mechanism", "ev/ev_casing",
             "ev/void_miner", "ev/platinum_group_sludge", "ev/terrasteel", "ev/imbued_slates",
             "ev/epoxy_board", "ev/printed_epoxy_board", "ev/emitters_and_sensors",
             "ev/elite_table", "ev/assembly_line", "ev/cleanroom", "ev_network/me_ports",
             "ae2_ev/cell_64k", "ae2_ev/assembler_matrix", "ae2_ev/singularity",
             "titanium_exchange",
         ],
         text=["Sieve compressed crushed granite through an iron mesh for raw tetrahedrite. Crush it, grind the "
               "crushed ore into impure dust and centrifuge it into tetrahedrite dust. An electrolyzer takes "
               "water and gives oxygen and hydrogen; collect 3000 mB oxygen for this batch.",
               "Connect all four GregTech ME ports on your formed Electric Blast Furnace to one active "
               "network. Disable working and clear its input port targets. Open your furnace, put one "
               "tetrahedrite dust and 3000 mB oxygen in ME storage, then configure the input bus and hatch "
               "for those amounts. Wait until the ports have stocked the ingredients, then re-enable working.",
               "Leave space for all three outputs. The milestone records the native tetrahedrite metallurgy "
               "batch after 1 cupric oxide dust, 3 tiny antimony trioxide dust and 2000 mB sulfur dioxide "
               "have returned from the ports into the same network."]),
]

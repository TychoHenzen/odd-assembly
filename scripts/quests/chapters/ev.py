from quest_data import gate, item, quest

TITLE = "8. Extreme Voltage"
ICON = "gtceu:ev_machine_hull"
GROUP = "milestone2"
COIN = "odd:titanium_coin"

QUESTS = [
    gate("ev_hull", "EV Machine Hull", 0, 1.5, item("gtceu:ev_machine_hull"),
         after=["hv/ore_factory", "hv/hv_field_generator", "hv/hv_emitter", "hv/stainless_coin"],
         text=["Extreme Voltage starts with an EV machine hull. Make it after the HV ore factory so the "
               "tungsten supply is ready for the machines ahead."]),
    quest("ev_motor", "EV Electric Motor", 1.5, 2.75, item("gtceu:ev_electric_motor", 2),
          after=["ev_hull"],
          text=["The EV motor is the moving part in the tier's first large machine. Build a pair before "
                "you assemble the void miner."]),
    gate("void_miner", "Tier-One Void Miner", 3, 1.5,
         [item("gtceu:raw_tungstate"), item("gtceu:platinum_group_sludge_dust")],
         after=["ev_hull", "ev_motor"],
         text=["The tier-one void miner runs without an ore vein. It supplies tungsten and platinum-group "
               "sludge. Feed the sludge to the chemical reactor for iridium, osmium and platinum.",
               "Use EV power and keep the output buses clear so the miner can keep producing."]),
    quest("platinum_group_sludge", "Platinum-Group Sludge", 4.75, 1.5,
          [item("gtceu:raw_platinum", 4), item("gtceu:iridium_dust", 2), item("gtceu:osmium_dust", 2)],
          after=["void_miner"],
          text=["A chemical reactor combines four platinum-group sludge dust with sulfuric acid to recover "
                "platinum, iridium and osmium. This route works in a void world without natural ore veins."]),
]

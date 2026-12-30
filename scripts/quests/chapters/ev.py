from quest_data import gate, item, quest

TITLE = "8. Extreme Voltage"
ICON = "gtceu:ev_machine_hull"
GROUP = "milestone2"
COIN = "odd:titanium_coin"

QUESTS = [
    gate("ev_hull", "EV Machine Hull", 0, 1.5, item("gtceu:ev_machine_hull"),
         after=["hv/ore_factory", "hv/hv_field_generator", "hv/hv_emitter", "hv/stainless_coin", "ev_casing"],
         text=["Extreme Voltage starts with an EV machine hull. Make it after the HV ore factory and EV casing "
               "line so the tungsten supply is ready for the machines ahead."]),
    quest("ev_motor", "EV Electric Motor", 1.5, 2.75, item("gtceu:ev_electric_motor", 2),
          after=["ev_hull"],
          text=["The EV motor is the moving part in the tier's first large machine. Build a pair before "
                "you assemble the void miner."]),
    gate("ev_mechanism", "EV Mechanism", 3, 4.5, item("odd:ev_mechanism", 4),
         after=["ev_motor"],
         text=["Every EV robot arm and conveyor module takes an EV mechanism. Start with a titanium plate: "
               "deployers add a small titanium gear, a small platinum spring and a platinum cable, then a "
               "mechanical press closes the part. It makes one mechanism after four passes around the line.",
               "For a steady line, feed plates to the first deployer with a pattern provider. Let a belt return "
               "the unfinished mechanism to that deployer until it has made four passes, then use a filtered "
               "funnel to take finished mechanisms off the belt."]),
    gate("ev_casing", "EV Machine Casing", -1.5, 4.5, item("gtceu:ev_machine_casing", 4),
         after=["hv/ore_factory", "steam/blaze_burner", "mv/mv_circuit_assembler", "mv/polyethylene",
                "hv/plastic_board", "hv/hv_assembler", "hv/hv_mechanism"],
         text=["Four EV casings take 32 titanium plates and four filled casing cores. Make each core by mixing "
               "four titanium bolts with blaze powder in a basin under a mixer and a blaze burner fed with blaze "
               "cake for superheated mixing; ordinary heat does not work. Then a spout pours 250 mB of lava onto "
               "each core.",
               "Feed the finished cores and titanium plates into the 8x8 mechanical crafter array, and belt the "
               "four casings away. Use a pattern provider or belts for both ingredients and keep the burner "
               "supplied with blaze cake so the mixer and spout can make cores for repeated batches."],
         hide_lines=True),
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

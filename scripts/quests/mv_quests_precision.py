from quest_data import gate, item

PRECISION_QUESTS = [
    gate("electrolyzer", "Electrolyzer", 5.25, 0.25,
         [item("gtceu:lv_electrolyzer"), item("odd:electrolyzed_silicon", 8)],
         after=["lv/power"],
         text=["An electrolyzer splits silicon dioxide into silicon dust. Every silicon boule starts with this "
               "electrolyzed silicon, so the factory needs a steady supply.",
               "Feed silicon dioxide into an LV electrolyzer and pipe the silicon dust and electrolyzed silicon "
               "out to a chest. A hopper or item pipe can keep it running without a player nearby."]),
    gate("electromagnetic_separator", "Electromagnetic Separator", 12.9375, 20.6875,
         [item("gtceu:lv_electromagnetic_separator"), item("odd:separated_magnetite", 16)],
         after=["lv/power", "steam/lv_mechanism"],
         text=["The electromagnetic separator turns magnetite dust into separated magnetite. "
               "Every MV electric motor takes separated magnetite.",
               "Feed magnetite dust into an LV electromagnetic separator and send the output to storage. "
               "A hopper or item pipe can feed and empty it while the motor line runs."]),
    gate("thermal_centrifuge", "Thermal Centrifuge", 0.25, 12.1875,
         [item("gtceu:lv_thermal_centrifuge"), item("gtceu:refined_lapis_ore", 16)],
         after=["lv/power"],
         text=["The thermal centrifuge refines crushed lapis ore, which the factory processes by the thousands. "
               "It also extracts the sodalite dust used to make silicon and aluminium.",
               "Feed crushed lapis ore into an LV thermal centrifuge and pipe the refined ore and byproducts "
               "out to separate buffers. Keep the inputs and outputs moving so the factory cannot jam."]),
]

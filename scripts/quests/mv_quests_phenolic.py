from quest_data import fluid, gate

PHENOLIC_QUESTS = [
    gate("brewery", "Brewery Mash", 7.984375, 7.484375, fluid("odd:brewery_mash", 1000),
         after=["lv/power", "lv/circuit"],
         text=["The brewery turns oak logs and water into mash for the phenolic circuit-board line. An LV brewery "
               "runs this 16 EU/t recipe; every batch of boards needs it before the fermenter can do its part.",
               "To automate it, feed oak logs from a chest and water through a fluid pipe, power the LV brewery, and "
               "pipe its mash into an LV fermenter. Keep the output in a tank so the board line never waits for it."]),
    gate("fermenter", "Fermented Mash", 7.984375, 9.359375, fluid("odd:fermented_mash", 1000),
         after=["brewery"],
         text=["The fermenter turns brewery mash into the substrate used by every phenolic circuit-board batch. An LV "
               "fermenter runs this 16 EU/t recipe; a brewery cannot make this fluid on its own.",
               "To automate it, pipe brewery mash into an LV fermenter and route the fermented mash to the board "
               "assembler. A tank between them buffers both machines."]),
    gate("gas_collector", "Collected Air", 8.234375, 5.609375, fluid("odd:collected_air", 1000),
         after=["lv/power", "lv/circuit", "steam/lv_mechanism"],
         text=["The gas collector takes air from the overworld and supplies the phenolic-board line. It needs to run "
               "in the overworld; an imported tank is not a substitute for collecting it.",
               "To automate it, supply a fluid filter from a chest and power an LV gas collector. Pipe its output into "
               "an LV air scrubber. Keep the collector and scrubber loaded with the board line."]),
    gate("air_scrubber", "Scrubbed Air", 8.6875, 3.734375, fluid("odd:scrubbed_air", 1000),
         after=["gas_collector", "steam/lv_mechanism"],
         text=["The air scrubber uses charcoal dust to clean collected air. The phenolic-board assembler needs the "
               "scrubbed output, not raw air.",
               "To automate it, pipe collected air into an LV air scrubber, feed charcoal dust from a chest, and send "
               "the scrubbed air to the board assembler."]),
]

from quest_data import fluid, gate, item

TITLE = "GregTech Machine Gates"
ICON = "gtceu:lv_packer"
GROUP = "milestone1"

QUESTS = [
    gate("packer", "Packed Core Lid", 0, 0, item("odd:packed_core_lid", 6),
         after=["lv/hull", "steam/macerator", "steam/latex", "steam/rubber", "steam/saw_deployer", "steam/lv_mechanism",
                "lv/slug", "lv/motor", "lv/circuit", "lv/power", "electronics/tubes"], hide_lines=True,
         text=["Every MV core needs six packed core lids. Only the LV packer turns clad steel, a fluid tank or a "
               "redstone block into one.",
               "To automate it, feed core material from a chest or belt into the packer's input bus and route "
               "its output bus to a drawer. "
               "Keep enough material moving for each field."]),
    gate("fluid_heater", "Core Steam", 0, 3, fluid("odd:core_steam", 1000),
         after=["lv/hull", "steam/macerator", "steam/latex", "steam/rubber", "steam/saw_deployer", "steam/lv_mechanism",
                "lv/slug", "lv/motor", "lv/circuit", "lv/power", "electronics/tubes"], hide_lines=True,
         text=["The canner needs steam for every canned core corner, and only the LV fluid heater makes this "
               "core steam.",
               "To automate it, pipe water into the fluid heater and pipe core steam from its output to the canner. "
               "Keep the fluid line loaded while the cores are being made."]),
    gate("canner", "Canned Core Corner", 3, 3, item("odd:canned_core_corner", 4),
         after=["lv/hull", "steam/macerator", "steam/latex", "steam/rubber", "steam/saw_deployer", "steam/lv_mechanism",
                "lv/slug", "lv/motor", "lv/circuit", "lv/power", "electronics/tubes",
                "miniature/coil_field", "fluid_heater"],
         hide_lines=True,
         text=["Every MV core needs four canned core corners. Only the LV canner seals a steel frame, "
               "firebricks, a cupronickel coil block, mana glass or quartz glass with core steam.",
               "To automate it, feed core material from a chest or belt, pipe in core steam from the fluid "
               "heater, and send the "
               "output bus to a drawer. The machine needs four corners for each field."]),
]

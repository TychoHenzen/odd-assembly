"""The MV shop page: what it sells, as (item, amount, title) under each heading.

Prices come from prices.py. An item that a page sold once keeps its page.
"""

PAGE = ("mv", "Shop: Medium Voltage", "odd:aluminium_coin", {
    "Raw Materials": [
        ("gtceu:raw_cobaltite", 8, "Raw Cobaltite"),
        ("gtceu:raw_vanadium_magnetite", 8, "Raw Vanadium Magnetite"),
        ("gtceu:raw_platinum", 4, "Raw Platinum"),
        ("gtceu:certus_quartz_gem", 32, "Certus Quartz"),
        ("ae2:sky_dust", 16, "Sky Stone Dust"),
        ("gtceu:raw_garnierite", 8, "Raw Garnierite"),
        ("gtceu:raw_chromite", 8, "Raw Chromite"),
        ("ae2:fluix_crystal", 16, "Fluix Crystals"),
    ],
    "Components": [
        ("gtceu:aluminium_ingot", 16, "Aluminium Ingots"),
        ("gtceu:good_electronic_circuit", 2, "Good Electronic Circuits"),
        ("gtceu:basic_integrated_circuit", 4, "Basic Integrated Circuits"),
        ("gtceu:mv_electric_motor", 2, "MV Electric Motors"),
        ("ae2:logic_processor", 4, "Logic Processors"),
        ("ae2:engineering_processor", 4, "Engineering Processors"),
        ("ae2:calculation_processor", 4, "Calculation Processors"),
        ("gtceu:mv_emitter", 2, "MV Emitters"),
        ("gtceu:mv_sensor", 2, "MV Sensors"),
        ("gtceu:mv_electric_pump", 2, "MV Electric Pumps"),
        ("gtceu:good_integrated_circuit", 2, "Good Integrated Circuits"),
        ("gtceu:polyethylene_plate", 8, "Polyethylene Sheets"),
        ("gtceu:kanthal_ingot", 8, "Kanthal Ingots"),
        ("gtceu:magnetic_steel_rod", 8, "Magnetic Steel Rods"),
    ],
    "Quality of Life": [
        ("functionalstorage:netherite_upgrade", 1, "Netherite Drawer Upgrade"),
        ("toms_storage:ts.adv_wireless_terminal", 1, "Advanced Wireless Terminal"),
        ("extendedcrafting:advanced_auto_table", 1, "Advanced Auto Table"),
        ("ae2:item_storage_cell_1k", 1, "1k Storage Cell"),
        ("ae2:item_storage_cell_4k", 1, "4k Storage Cell"),
        ("ae2:blank_pattern", 16, "Blank Patterns"),
        ("ae2:crafting_accelerator", 1, "Co-Processor"),
        ("merequester:requester", 1, "ME Requester"),
        ("ae2netanalyser:network_analyser", 1, "Network Analyser"),
    ],
})

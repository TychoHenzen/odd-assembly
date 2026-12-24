"""The LV shop page: what it sells, as (item, amount, title) under each heading.

Prices come from prices.py. An item that a page sold once keeps its page.
"""

PAGE = ("lv", "Shop: Low Voltage", "odd:steel_coin", {
    "Raw Materials": [
        ("gtceu:raw_aluminium", 16, "Raw Aluminium"),
        ("gtceu:raw_realgar", 8, "Raw Realgar"),
        ("gtceu:raw_sphalerite", 8, "Raw Sphalerite"),
    ],
    "Components": [
        ("gtceu:tin_single_cable", 16, "Tin Cables"),
        ("gtceu:basic_electronic_circuit", 4, "Basic Electronic Circuits"),
        ("gtceu:lv_electric_motor", 2, "LV Electric Motors"),
        ("gtceu:powderbarrel", 4, "Powderbarrels"),
    ],
    "Quality of Life": [
        ("toms_storage:ts.crafting_terminal", 1, "Crafting Terminal"),
        ("functionalstorage:storage_controller", 1, "Storage Controller"),
        ("createaddition:electric_motor", 1, "Create Electric Motor"),
        ("computercraft:turtle_normal", 1, "Turtle"),
        ("computercraft:turtle_advanced", 1, "Advanced Turtle"),
        ("advancedperipherals:chunk_controller", 1, "Chunk Controller"),
        ("extendedcrafting:basic_auto_table", 1, "Basic Auto Table"),
    ],
})

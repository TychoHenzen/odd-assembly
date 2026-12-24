"""The HV shop page: what it sells, as (item, amount, title) under each heading.

Prices come from prices.py. An item that a page sold once keeps its page.
"""

PAGE = ("hv", "Shop: High Voltage", "odd:stainless_steel_coin", {
    "Raw Materials": [
        ("gtceu:raw_ilmenite", 8, "Raw Ilmenite"),
        ("gtceu:raw_scheelite", 4, "Raw Scheelite"),
    ],
    "Components": [
        ("gtceu:stainless_steel_ingot", 16, "Stainless Steel Ingots"),
        ("gtceu:hv_electric_motor", 8, "HV Electric Motors"),
    ],
    "Quality of Life": [
        ("ae2:item_storage_cell_16k", 1, "16k Storage Cell"),
        ("expatternprovider:ex_pattern_provider", 4, "Extended Pattern Providers"),
    ],
})

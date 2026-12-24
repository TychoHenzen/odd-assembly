"""The Steam Age shop page: what it sells, as (item, amount, title) under each heading.

Prices come from prices.py. An item that a page sold once keeps its page.
"""

PAGE = ("steam", "Shop: Steam Age", "odd:bronze_coin", {
    "Raw Materials": [
        ("exnihilosequentia:iron_pieces", 16, "Iron Pieces"),
        ("exnihilosequentia:copper_pieces", 16, "Copper Pieces"),
        ("exnihilosequentia:tin_pieces", 16, "Tin Pieces"),
        ("exnihilosequentia:lead_pieces", 16, "Lead Pieces"),
        ("exnihilosequentia:nickel_pieces", 16, "Nickel Pieces"),
        ("exnihilosequentia:gold_pieces", 8, "Gold Pieces"),
        ("exnihilosequentia:silver_pieces", 8, "Silver Pieces"),
        ("minecraft:redstone", 16, "Redstone Dust"),
        ("gtceu:raw_sulfur", 8, "Raw Sulfur"),
        ("exnihilosequentia:crushed_andesite", 32, "Crushed Andesite"),
        ("exnihilosequentia:crushed_diorite", 32, "Crushed Diorite"),
        ("exnihilosequentia:crushed_granite", 32, "Crushed Granite"),
        ("allthecompressed:gravel_1x", 8, "Compressed Gravel"),
        ("minecraft:oak_log", 32, "Oak Logs"),
        ("gtceu:raw_tin", 8, "Raw Tin"),
        ("gtceu:crushed_iron_ore", 16, "Crushed Iron Ore"),
        ("gtceu:sticky_resin", 16, "Sticky Resin"),
        ("allthecompressed:sand_1x", 8, "Compressed Sand"),
        ("odd:compressed_dust", 8, "Compressed Dust"),
        ("odd:compressed_crushed_granite", 8, "Compressed Crushed Granite"),
    ],
    "Components": [
        ("gtceu:bronze_ingot", 16, "Bronze Ingots"),
        ("gtceu:steel_ingot", 16, "Steel Ingots"),
        ("gtceu:rubber_plate", 8, "Rubber Sheets"),
        ("create:andesite_alloy", 16, "Andesite Alloy"),
        ("create:brass_casing", 4, "Brass Casings"),
        ("create:mechanical_crafter", 4, "Mechanical Crafters"),
        ("create:mechanical_press", 1, "Mechanical Press"),
        ("create:deployer", 1, "Deployer"),
        ("gtceu:bronze_plate", 16, "Bronze Plates"),
        ("gtceu:red_alloy_single_cable", 16, "Red Alloy Cables"),
    ],
    "Quality of Life": [
        ("exnihilosequentia:iron_mesh", 1, "Iron Mesh"),
        ("exnihilosequentia:diamond_mesh", 1, "Diamond Mesh"),
        ("functionalstorage:oak_1", 4, "Drawers"),
        ("functionalstorage:copper_upgrade", 1, "Copper Drawer Upgrade"),
        ("functionalstorage:gold_upgrade", 1, "Gold Drawer Upgrade"),
        ("functionalstorage:diamond_upgrade", 1, "Diamond Drawer Upgrade"),
        ("toms_storage:ts.storage_terminal", 1, "Storage Terminal"),
        ("toms_storage:ts.inventory_connector", 1, "Inventory Connector"),
        ("create:item_vault", 4, "Item Vaults"),
        ("treetap:tap", 1, "Tree Tap"),
    ],
})

from quest_data import item, quest

TITLE = "2. Sifting for Metal"
ICON = "exnihilosequentia:iron_pieces"
GROUP = "milestone1"

QUESTS = [
    quest("iron", "Iron Pieces", 0, 0, item("exnihilosequentia:iron_pieces", 16),
          text="Sift gravel with a flint mesh for iron pieces. Four pieces make one raw iron, which you can smelt."),
    quest("copper", "Copper Pieces", 0, 1.5, item("exnihilosequentia:copper_pieces", 16),
          text="Copper pieces come from gravel. Crushed granite gives raw tetrahedrite, which is a copper ore too."),
    quest("tin", "Tin Pieces", 0, 3, item("exnihilosequentia:tin_pieces", 16),
          text="Tin pieces come from gravel. Crushed granite gives raw cassiterite, which is a tin ore."),
    quest("iron_mesh", "Iron Mesh", 2, 0, item("exnihilosequentia:iron_mesh"), after=["iron"],
          text="An iron mesh gives more metal and new drops, such as quartz and diamonds. It is also the first "
               "mesh that can hold compressed blocks."),
    quest("bronze", "Bronze", 2, 2.25, item("gtceu:bronze_ingot", 16), after=["copper", "tin"],
          text="Three copper and one tin make bronze, the metal of the steam age."),
    quest("lead_nickel", "Lead and Nickel", 4, 0, [item("exnihilosequentia:lead_pieces", 16), item("exnihilosequentia:nickel_pieces", 16)],
          after=["iron_mesh"],
          text="Lead pieces come from gravel and nickel pieces come from dust. You need lead for solder, and "
               "nickel for the coils of your first blast furnace."),
    quest("raw_ore", "Raw Ore", 2, 4, item("gtceu:raw_tin", 4), after=["tin"],
          text=["Four pieces of a metal make one raw ore. You can smelt raw ore at once, or run it through "
                "GregTech machines later for more metal and useful byproducts.",
                "Zinc pieces make raw sphalerite and uranium pieces make raw uraninite, because GregTech has "
                "no raw ore of the pure metal."]),
    quest("drawers", "Drawers", 0, -3, item("functionalstorage:oak_1"),
          text="Sieving fills chests quickly. A drawer needs only wood and holds a large amount of one item. "
               "Any kind of wood works."),
    quest("terminal", "Storage Terminal", 2, -3,
          [item("toms_storage:ts.storage_terminal"), item("toms_storage:ts.inventory_connector")],
          after=["drawers", "iron"],
          text="Place the inventory connector against your chests and drawers, and the terminal on the "
               "connector. The terminal shows everything they hold in one list. Cables reach storage that is "
               "further away."),
    quest("compression", "Compressed Gravel", 4, -1.5, item("allthecompressed:gravel_1x", 4), after=["iron_mesh"],
          text="Nine gravel make one compressed gravel. A sieve with an iron mesh or better gives about eight "
               "times the drops from it, in a single sift. You lose a little material and save a lot of time."),
    quest("compressed_rest", "Compress Everything", 6, -1.5,
          [item("allthecompressed:sand_1x"), item("odd:compressed_dust"), item("odd:compressed_crushed_granite")],
          after=["compression"],
          text="Sand, dust, crushed andesite, crushed diorite, crushed granite, crushed netherrack and crushed "
               "end stone can be compressed and sifted in the same way."),
    quest("dust", "Redstone and Sulfur", 4, 1.5, [item("minecraft:redstone", 16), item("gtceu:raw_sulfur", 4)],
          after=["iron_mesh"],
          text="Hammer sand into dust and sift the dust. It gives redstone, sulfur, lapis and nickel. An iron "
               "mesh adds glowstone and blaze powder."),
    quest("sand", "Precious Sand", 4, 3, [item("exnihilosequentia:gold_pieces", 4), item("exnihilosequentia:silver_pieces", 4)],
          after=["iron_mesh"],
          text="Sand gives gold, silver, salt and saltpeter with a flint mesh. An iron mesh adds nether quartz "
               "and apatite."),
    quest("rocks", "Three Rocks", 6, 1.5,
          [item("exnihilosequentia:crushed_andesite"), item("exnihilosequentia:crushed_diorite"),
           item("exnihilosequentia:crushed_granite")],
          after=["sand"],
          text=["Hammer andesite, diorite and granite to crush them. Andesite holds aluminium, diorite holds "
                "certus quartz and cobalt, and granite holds tin, copper and uranium.",
                "Pebbles are a slow way to get these rocks. Two cobblestone and two nether quartz make two "
                "diorite, and one diorite and one cobblestone make two andesite."]),
    quest("diamond_mesh", "Diamond Mesh", 6, 0, item("exnihilosequentia:diamond_mesh"), after=["iron_mesh"],
          text="A diamond mesh nearly doubles most metals. It is also the only way to sift platinum, which "
               "comes from crushed diorite."),
]

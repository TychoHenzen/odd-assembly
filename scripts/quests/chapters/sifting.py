from quest_data import item, quest

TITLE = "2. Sifting for Metal"
ICON = "exnihilosequentia:iron_pieces"
GROUP = "milestone1"

QUESTS = [
    quest("iron", "Iron Pieces", 0, 0, item("exnihilosequentia:iron_pieces", 16),
          text="Sift gravel for iron pieces and combine them into ore."),
    quest("copper", "Copper Pieces", 0, 1.5, item("exnihilosequentia:copper_pieces", 16)),
    quest("tin", "Tin Pieces", 0, 3, item("exnihilosequentia:tin_pieces", 16)),
    quest("iron_mesh", "Iron Mesh", 2, 0, item("exnihilosequentia:iron_mesh"), after=["iron"],
          text="Iron mesh gives more and rarer drops."),
    quest("bronze", "Bronze", 2, 2.25, item("gtceu:bronze_ingot", 16), after=["copper", "tin"],
          text="Three copper and one tin make bronze, the metal of the steam age."),
    quest("lead_nickel", "Lead and Nickel", 4, 0, item("exnihilosequentia:lead_pieces", 16), after=["iron_mesh"],
          text="Placeholder: the GregTech ore unification for sifted metals is not done yet."),
]

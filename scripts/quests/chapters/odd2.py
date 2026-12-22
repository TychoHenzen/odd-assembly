from quest_data import check, quest

TITLE = "6. Odd Assembly: Stranger Crafting"
ICON = "minecraft:crafting_table"
GROUP = "milestone1"

QUESTS = [
    quest("extended", "Bigger Crafting Tables (coming)", 0, 0, check(),
          text="Placeholder: Extended Crafting tables, with automation through Auto Tables or AE2."),
    quest("lychee", "Crafting in the World (coming)", 0, 1.5, check(),
          text="Placeholder: Lychee recipes made by dropping items on blocks, lightning and more."),
    quest("create", "Contraptions (coming)", 0, 3, check(),
          text="Placeholder: one part made by Create sequenced assembly or mechanical crafters."),
    quest("botania", "Runic Altar (coming)", 0, 4.5, check(),
          text="Placeholder: one part made on the Botania runic altar."),
    quest("blood", "Blood Altar (coming)", 0, 6, check(),
          text="Placeholder: one part made on the Blood Magic altar."),
]

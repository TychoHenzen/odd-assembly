from quest_data import check, item, quest

TITLE = "4. Odd Assembly: Miniaturization"
ICON = "compactcrafting:field_projector"
GROUP = "milestone1"

QUESTS = [
    quest("projectors", "Field Projectors", 0, 0, item("compactcrafting:field_projector", 4),
          text="Four field projectors facing each other create a miniaturization field. Blocks placed in the"
               " field and a catalyst thrown into it are compressed into something new."),
    quest("first_craft", "First Miniaturization (coming)", 2, 0, check(), after=["projectors"],
          text="Placeholder: the first required miniaturization recipe is not written yet. It must be needed"
               " before MV."),
    quest("turtle", "Turtle", 4, -1, item("computercraft:turtle_normal"), after=["first_craft"],
          text="Turtles can place blocks and drop items, which is exactly what a miniaturization field "
               "needs."),
    quest("chunky", "Chunk Controller", 6, -1, item("advancedperipherals:chunk_controller"), after=["turtle"],
          text="Equip a turtle with a chunk controller and it keeps its own chunk loaded while it works."),
    quest("automate", "Automated Miniaturization (coming)", 6, 1, check(), after=["turtle"],
          text="Placeholder: program a turtle to run a miniaturization recipe on its own."),
]

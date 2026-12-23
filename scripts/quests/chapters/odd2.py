from quest_data import check, item, quest

TITLE = "6. Odd Assembly: Stranger Crafting"
ICON = "minecraft:crafting_table"
GROUP = "milestone1"

QUESTS = [
    quest("extended", "Bigger Crafting Tables", 0, 0, item("extendedcrafting:basic_table"),
          text="Extended Crafting has tables for recipes that do not fit a normal crafting table. The basic table is "
               "a 3x3 grid, and every bigger table is built from the one before it."),
    quest("auto_table", "Basic Auto Table", 2, 0, item("extendedcrafting:basic_auto_table"),
          after=["extended", "lv/circuit"],
          text="An auto table crafts by itself. Give it power, save a recipe in it, and let pipes or hoppers bring the "
               "items and take the result."),
    quest("advanced_table", "Advanced Crafting Table", 4, 0, item("extendedcrafting:advanced_table"),
          after=["extended", "mv/aluminium"],
          text="The 5x5 table takes a block of aluminium, so it belongs to MV."),
    quest("advanced_auto_table", "Advanced Auto Table", 6, 0, item("extendedcrafting:advanced_auto_table"),
          after=["advanced_table", "mv/good_circuit"],
          text="This is the 5x5 table that crafts by itself. It takes MV circuits."),
    quest("lychee", "Crafting in the World", 0, 1.5, item("allthecompressed:gravel_1x"),
          text=["Some recipes happen in the world. Put down a block of compressed gravel and let an anvil fall on it. "
                "The gravel breaks into one or two pieces of crushed iron, copper, tin, sphalerite or lead ore.",
                "The crushed ore can go straight into the wash of an encased fan."]),
    quest("diamonds", "Industrial Diamonds", 2, 1.5, [item("minecraft:diamond", 4), item("gtceu:powderbarrel")],
          after=["lychee"],
          text=["An explosion turns coal blocks into diamonds. Two coal blocks give one diamond, and one blast gives at "
                "most four.",
                "Dig a hole of one block and put obsidian on its other five sides. Put a powderbarrel into the hole, "
                "click it with a flint and steel, throw eight coal blocks in and run. TNT works as well."]),
    quest("diamond_turtle", "Automate the Diamonds", 4, 1.5, item("computercraft:turtle_advanced"),
          after=["diamonds", "miniature/turtle"],
          text=["Use an advanced turtle, because a blast destroys a normal one. Put it in front of the open side of the "
                "hole, facing it, and put one chest behind the turtle. Leave the other sides of the turtle free, "
                "because the blast reaches a little around it.",
                "Put a flint and steel, coal blocks and powderbarrels into the chest. Open the turtle and type "
                "diamonds, or diamonds 10 to stop after ten blasts. The diamonds go into the same chest."]),
    quest("create", "MV Mechanism", 0, 3, item("odd:mv_mechanism", 4),
          after=["steam/lv_mechanism", "mv/aluminium"],
          text=["Every MV robot arm and every MV conveyor module takes one MV mechanism.",
                "Start with an aluminium plate. Deployers add a small aluminium gear, a small aluminium spring and a "
                "copper cable, and then a press closes it. The part goes through all of this twice.",
                "To automate it, use the line of three deployers and a press from the LV mechanism. Let the belt bring "
                "the part back to the first deployer, and let a funnel with a filter take the finished mechanisms "
                "off."]),
]

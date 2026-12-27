from quest_data import check, item, quest  # noqa: F401

TITLE = "Storage and Tables"
ICON = "functionalstorage:compacting_drawer"
GROUP = "guides"

# The main line asks for the drawers, their upgrades, the controller, the terminals and the tables up to the
# advanced one. This chapter teaches how to sort, empty and void a storage network, and what each table is for.
QUESTS = [
    quest("compacting", "Compacting Drawer", 0, 1.5, item("functionalstorage:compacting_drawer"),
          after=["sifting/drawers", "sifting/dust"],
          text=["A compacting drawer holds one item and the blocks and nuggets that it crafts into, in one "
                "stack, and it turns between them by itself. Put iron ingots in, and take them out as nuggets "
                "or as a block.",
                "It suits the metals that your sieves, hammers and compressors give in every size, because one "
                "drawer then holds the whole family."]),
    quest("void", "Void Upgrade", 2, 0, item("functionalstorage:void_upgrade"), after=["compacting"],
          text=["A void upgrade destroys what a full drawer cannot take. The island needs it: a full drawer "
                "of flint stops the sifter that also finds your iron, and the flint is of no use.",
                "Put the upgrade on the drawer of flint, gravel or any drop that you will never craft with, and "
                "the sifter never waits. Do not put one on a drawer that holds something you need."]),
    quest("pushpull", "Pusher and Puller", 2, 1.5,
          [item("functionalstorage:pusher_upgrade"), item("functionalstorage:puller_upgrade")],
          after=["compacting"],
          text=["A pusher upgrade pushes a drawer's items into the chest or machine next to it. A puller "
                "upgrade pulls items out of the one next to it. Neither needs a pipe or a hopper.",
                "A puller on a drawer beside a sifter takes the drops out of it, and a pusher on a drawer "
                "beside the next machine feeds that machine, so the stone moves along without you."]),
    quest("fluid", "Fluid Drawer", 2, 3, item("functionalstorage:fluid_1"), after=["compacting"],
          text=["A fluid drawer holds one fluid and gives it to any pipe or pump that asks. It is the tank "
                "for latex, creosote or water that a line draws from.",
                "Pipes and pumps fill it and empty it, so the pump of the Create chapter can feed a line from it."]),
    quest("cable", "Cable and Filter", 0, 4.5,
          [item("toms_storage:ts.inventory_cable", 4), item("toms_storage:ts.inventory_cable_connector_filtered"),
           item("toms_storage:ts.item_filter")],
          after=["sifting/terminal"],
          text=["An inventory cable carries the contents of far away chests and drawers to your terminal. A "
                "filtered cable connector sits on a chest and shows the terminal only what its item filter "
                "lets through.",
                "Put the filter in the connector and a chest that holds a bit of everything shows as a chest "
                "of tin dust alone. That is how you sort a network before AE2 has taken over."]),
    quest("emitter", "Level Emitter", 2, 4.5, item("toms_storage:ts.level_emitter"), after=["cable"],
          text=["A level emitter gives a redstone signal when the amount of an item in the network is above "
                "or below a number that you set. Put it beside the cable and pick the item.",
                "Use it to shut a line off before its drawer fills, or to start one when the stock runs low. "
                "AE2 has its own emitter, which the quest \"Teach the Network Patience\" uses later."]),
    quest("tables", "Four Tables, Four Tiers", 0, 6.75, check(),
          after=["odd2/extended", "odd2/advanced_table"],
          text=["Extended Crafting has four tables. Each one is built from the one before it.",
                "The basic table, 3x3, belongs to LV. The pack asks nothing of it, and every bigger table needs "
                "one. Its first teacher is Bigger Crafting Tables, in Crafting in the World.",
                "The advanced table, 5x5, belongs to MV. It makes the ME controller, the ME drive, the wiring "
                "harness and the pocket anchor, and Advanced Crafting Table, in Crafting in the World, teaches "
                "it.",
                "The elite table, 7x7, belongs to EV. It will make the assembly line and the cleanroom. No "
                "quest teaches it yet.",
                "The ultimate table, 9x9, belongs to LuV. It will make the fusion reactor. No quest teaches it "
                "yet.",
                "Tick this quest when you know which table makes what."]),
]

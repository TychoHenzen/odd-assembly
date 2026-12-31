from quest_data import check, item, quest

TITLE = "9. EV Storage and Crafting"
ICON = "ae2:item_storage_cell_64k"
GROUP = "guides"

QUESTS = [
    quest("cell_64k", "64k Storage Cell", 0, 0, item("ae2:item_storage_cell_64k"),
          after=["ae2/cell_16k", "ev/ev_hull", "ev/ev_motor_core", "ev/ev_motor", "ev/ev_mechanism"],
          text=["An EV assembler makes the 64k component from three 16k components, a calculation processor and an "
                "EV circuit plus 144 mB soldering alloy. Put it in an item cell housing to make the largest cell "
                "at EV."]),
    quest("assembler_matrix", "Assembler Matrix", 6, 0,
          [item("expatternprovider:assembler_matrix_wall", 26),
           item("expatternprovider:assembler_matrix_pattern"),
           item("expatternprovider:assembler_matrix_speed"),
           item("expatternprovider:assembler_matrix_crafter"), check()],
          after=["cell_64k", "ae2/autocraft", "ae2/assembler", "ae2/ex_provider", "condenser"],
          text=["Build and form the assembler matrix with its wall, pattern, speed and crafter blocks. Connect it to "
                "the network and use a supported crafting pattern. Use a separate pattern provider for 5x5 "
                "processing."]),
    quest("condenser", "64k Matter Condenser", 3, 3, item("ae2:condenser"),
          after=["cell_64k"],
          text=["Put the 64k component in the matter condenser. It needs that much storage to turn "
                "256,000 cobblestone "
                "into a singularity in singularity mode."]),
    quest("singularity", "AE2 Singularity", 9, 3, item("ae2:singularity"),
          after=["condenser"],
          text=["Select singularity output mode and feed 256,000 cobblestone into the condenser. "
                "Keep the 64k component "
                "installed until the condenser produces the singularity."]),
]

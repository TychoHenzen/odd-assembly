from quest_data import check, item, quest

TITLE = "7. Medium Voltage"
ICON = "gtceu:mv_machine_hull"
GROUP = "milestone1"

QUESTS = [
    quest("aluminium", "Aluminium", 0, 0, item("gtceu:aluminium_ingot", 16),
          text="The electric blast furnace smelts aluminium dust into ingots. MV machines are made of it."),
    quest("good_circuit", "Good Circuit", 0, 1.5, item("gtceu:good_electronic_circuit", 2)),
    quest("mv_hull", "MV Machine Hull", 2, 0, item("gtceu:mv_machine_hull"), after=["aluminium"]),
    quest("mv_motor", "MV Motor", 4, -1.5, item("gtceu:mv_electric_motor", 2), after=["mv_hull"]),
    quest("mv_assembler", "MV Assembler", 4, 0, item("gtceu:mv_assembler"), after=["mv_hull", "good_circuit"]),
    quest("mv_circuit_assembler", "MV Circuit Assembler", 6, 0, item("gtceu:mv_circuit_assembler"), after=["mv_assembler"],
          text="Integrated circuits are cheaper and smaller than electronic ones."),
    quest("integrated", "Integrated Circuit", 8, 0, item("gtceu:basic_integrated_circuit", 4), after=["mv_circuit_assembler"]),
    quest("mv_chem", "MV Chemical Reactor", 4, 1.5, item("gtceu:mv_chemical_reactor"), after=["mv_hull"]),
    quest("ae2", "ME Network and Autocrafting (coming)", 10, 0, check(), after=["integrated"],
          text="Placeholder: Applied Energistics 2 arrives at MV, with tools that show why an autocraft is "
               "stuck."),
    quest("milestone", "Milestone 1 Complete", 12, 0, check(), after=["ae2", "mv_chem", "mv_motor"],
          text="This is the end of the first release. Later updates continue into HV."),
    quest("drilling_rig", "Oil from the Void", 6, 1.5, item("gtceu:mv_fluid_drilling_rig"), after=["mv_hull"],
          text=["There is no ground below your island, but the fluid drilling rig still finds fluid there. "
                "Build it anywhere over the void. It needs an MV energy hatch and an output hatch.",
                "The vein below decides what you get. Every vein is 128 blocks wide, and most of them hold oil. "
                "If yours holds natural gas, build the rig 128 blocks further on.",
                "A prospector shows fluid veins only from HV on, so at MV you have to try a spot."]),
    quest("mv_ores", "Ores for MV", 2, 1.5, [item("gtceu:raw_cobaltite", 4), item("gtceu:raw_vanadium_magnetite", 4)],
          text="Crushed diorite gives cobaltite and vanadium magnetite with an iron mesh or better."),
    quest("platinum", "Platinum", 2, 3, item("gtceu:raw_platinum", 4), after=["mv_ores"],
          text="Only a diamond mesh gives platinum pieces, and only from crushed diorite. Sift it compressed, "
               "because the pieces are rare."),
    quest("mv_storage", "Advanced Storage", 6, -1.5,
          [item("functionalstorage:netherite_upgrade"), item("toms_storage:ts.adv_wireless_terminal")],
          after=["mv_hull", "good_circuit"],
          text="The last drawer upgrade and the long range wireless terminal need aluminium plates and MV "
               "circuits here."),
]

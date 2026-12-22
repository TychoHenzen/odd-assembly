from quest_data import check, item, quest

TITLE = "7. Medium Voltage"
ICON = "gtceu:mv_machine_hull"
GROUP = "milestone1"

QUESTS = [
    quest("aluminium", "Aluminium", 0, 0, item("gtceu:aluminium_ingot", 16),
          text="Smelted in the electric blast furnace. MV machines are built from it."),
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
]

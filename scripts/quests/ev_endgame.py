from ev_controllers import CONTROLLER_QUESTS
from quest_data import gate, item, quest

ENDGAME_QUESTS = [
    gate("epoxy_board", "Epoxy Circuit Board", 3.5, 7.5, item("gtceu:epoxy_circuit_board", 2),
         after=["terrasteel", "imbued_slates", "hv/plastic_board", "ev_motor", "ev_mechanism"],
         hide_lines=True,
         text=["Two epoxy plates, eight gold foils and one imbued slate make two bare boards in the assembler. "
               "Etching each bare board into a printed board takes silver foil, glass wool and etchant, "
               "but no second slate."]),
    gate("printed_epoxy_board", "Print the Epoxy Boards", 4.5, 9,
         item("gtceu:epoxy_printed_circuit_board", 2),
         after=["epoxy_board"],
         hide_lines=True,
         text=["Etch the slate-fed bare boards with silver foil, glass wool and etchant. This step makes the printed "
               "boards needed for EV emitters and sensors and does not use another slate."]),
    *CONTROLLER_QUESTS,
    quest("emitters_and_sensors", "EV Emitters and Sensors", 5.5, 10.5,
          [item("gtceu:ev_emitter"), item("gtceu:ev_sensor")],
          after=["ev_hull", "ev_motor", "terrasteel", "printed_epoxy_board"],
          hide_lines=True,
          text=["Every EV emitter and sensor takes Terrasteel from the Terrestrial Agglomeration Plate. Make the "
                "epoxy printed boards from the slate-fed bare boards first, then use the recipe viewer to build "
                "both parts. Keep the plate's buffered mana supply and the altar's slate line running for batches."]),
]

"""Parts and automation quests for the High Voltage chapter."""
from quest_data import item, quest, route

HV_PART_QUESTS = [
    quest("hv_emitter", "HV Emitter", 6.5, 7.5, item("gtceu:hv_emitter"),
          after=["botania/rune_turtle", "blood/third_tier", "plastic_board",
                 "mv/mv_assembler", "mv/mv_circuit_assembler"],
          text=["The HV emitter takes seasonal runes, gold cables and HV circuits. Make the runes on the runic altar "
                "with the turtle program runes. HV circuits start with a plastic board; feed the ingredients into "
                "the blood altar with pipes to make reinforced slates for those boards. "
                "The assembler finishes the emitter."]),
    quest("plastic_board", "Plastic Circuit Board", 5.25, 7.75, item("gtceu:plastic_circuit_board"),
          after=["mv/polyethylene", "blood/third_tier"],
          text=["A chemical reactor or large chemical reactor makes two boards from polyethylene plates, copper "
                "foils, sulfuric acid and a reinforced slate. Keep the altar supplied with pipes, and route the "
                "boards out of the reactor into your circuit line."]),
    route("gold_cable", "Gold Cable", 0.5, 1.0, item("gtceu:gold_single_cable"),
          after=["mv/polyethylene"],
          text=["Drop bare gold wire into a one-block-deep pool of liquid polyethylene. Each wire soaks for two "
                "seconds and comes out as gold cable, the cable of HV machines. A bucket treats about eight wires.",
                "A turtle running dip gold or a Create spout can keep the pool supplied. The bucket comes from "
                "the same polyethylene that GregTech makes for the rest of the tier."]),
]

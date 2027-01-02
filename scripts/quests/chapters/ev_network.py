from quest_data import item, quest

TITLE = "EV Network Connections"
ICON = "gtceu:me_input_bus"
GROUP = "guides"

QUESTS = [
    quest("me_ports", "GregTech ME Buses and Hatches", 0, 0,
          [item("gtceu:me_input_bus"), item("gtceu:me_output_bus"),
           item("gtceu:me_input_hatch"), item("gtceu:me_output_hatch")],
          after=["ev/ev_hull", "ev/ev_motor", "ev/ev_mechanism"],
          text=["GregTech's ME input and output buses carry items; its ME input and output hatches carry fluids. "
                "Make each from one matching EV port, one AE2 cable interface "
                "and two speed cards, then install them in the matching input and output "
                "positions of a multiblock.",
                "For a recipe with item and fluid inputs and outputs, connect the multiblock to the ME network. "
                "The input bus and input hatch pull the ingredients, while the output bus "
                "and output hatch return products. The EV tetrahedrite route in the milestone "
                "chapter returns cupric oxide, tiny antimony trioxide and sulfur dioxide."]),
]

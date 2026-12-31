from ev_endgame import ENDGAME_QUESTS
from quest_data import gate, item, quest

TITLE = "8. Extreme Voltage"
ICON = "gtceu:ev_machine_hull"
GROUP = "milestone2"
COIN = "odd:titanium_coin"

QUESTS = [
    gate("ev_hull", "EV Machine Hull", 0, 1.5, item("gtceu:ev_machine_hull"),
         after=["hv/ore_factory", "hv/hv_field_generator", "hv/hv_emitter", "hv/stainless_coin", "ev_casing"],
         text=["Extreme Voltage starts with an EV machine hull. Make it after the HV ore factory and EV casing "
               "line so the tungsten supply is ready for the machines ahead.",
               "Before the cleanroom, make the first EV workstation in a circuit assembler with molten tin. "
               "It runs without a cleanroom and supplies the circuit for the vacuum freezer that cools titanium."]),
    gate("ev_motor_core", "Miniaturized EV Motor Cores", 1.5, 1.5, item("odd:ev_motor_core", 2),
         after=["ev_hull", "hv/field_catalyst"],
         hide_lines=True,
         text=["The 5x5x5 field makes two EV motor cores from titanium frames, EV hulls and a wiring harness. "
               "It takes five layers, so a 3x3x3 field cannot make this pattern.",
               "Build the four projectors six blocks from the field's center, with the Match Field Proxy linked "
               "to one projector. Put a turtle with an Advanced Peripherals chunk controller "
               "centered over the field with one empty block above its top layer, "
               "a supply chest in front and an output chest behind. Give it fuel, field blocks and catalysts, "
               "then run `field ev_motor_core list` to check the supply counts and `field ev_motor_core 2` "
               "to make two batches without a player online. Keep the turtle's chunk loaded while it works."]),
    quest("ev_motor", "EV Electric Motor", 2, 2.75, item("gtceu:ev_electric_motor", 2),
          after=["ev_hull", "ev_motor_core"],
          hide_lines=True,
          text=["Every EV electric motor recipe takes an EV motor core made in the 5x5x5 field, along with an "
                "EV circuit, titanium rod and platinum cable. The HV assembler makes the motor at 480 EU/t. "
                "Build a pair before you assemble the void miner."]),
    gate("ev_mechanism", "EV Mechanism", 3, 4.5, item("odd:ev_mechanism", 4),
         after=["ev_motor"],
         text=["Every EV robot arm and conveyor module takes an EV mechanism. Start with a titanium plate: "
               "deployers add a small titanium gear, a small platinum spring and a platinum cable, then a "
               "mechanical press closes the part. It makes one mechanism after four passes around the line.",
               "For a steady line, feed plates to the first deployer with a pattern provider. Let a belt return "
               "the unfinished mechanism to that deployer until it has made four passes, then use a filtered "
               "funnel to take finished mechanisms off the belt."]),
    gate("ev_casing", "EV Machine Casing", -1.75, 1.5, item("gtceu:ev_machine_casing", 4),
         after=["hv/ore_factory", "steam/blaze_burner", "mv/mv_circuit_assembler", "mv/polyethylene",
                "hv/plastic_board", "hv/hv_assembler", "hv/hv_mechanism"],
         text=["Four EV casings take 32 titanium plates and four filled casing cores. Make each core by mixing "
               "four titanium bolts with blaze powder in a basin under a mixer and a blaze burner fed with blaze "
               "cake for superheated mixing; ordinary heat does not work. Then a spout pours 250 mB of lava onto "
               "each core.",
               "Feed the finished cores and titanium plates into the 8x8 mechanical crafter array, and belt the "
               "four casings away. Use a pattern provider or belts for both ingredients and keep the burner "
               "supplied with blaze cake so the mixer and spout can make cores for repeated batches."]),
    gate("void_miner", "Tier-One Void Miner", 3, 1.5,
         [item("gtceu:raw_tungstate"), item("gtceu:platinum_group_sludge_dust")],
         after=["ev_hull", "ev_motor"],
         hide_lines=True,
         text=["The tier-one void miner runs without an ore vein. It supplies tungsten and platinum-group "
               "sludge. Feed the sludge to the chemical reactor for iridium, osmium and platinum.",
               "Use EV power and keep the output buses clear so the miner can keep producing."]),
    quest("platinum_group_sludge", "Platinum-Group Sludge", 4.75, 1.5,
          [item("gtceu:raw_platinum", 4), item("gtceu:iridium_dust", 2), item("gtceu:osmium_dust", 2)],
          after=["void_miner"],
          text=["A chemical reactor combines four platinum-group sludge dust with sulfuric acid to recover "
                "platinum, iridium and osmium. This route works in a void world without natural ore veins."]),
    quest("terrasteel", "Terrasteel for the EV Line", 1.5, 6.5, item("botania:terrasteel_ingot", 2),
          after=["ev_hull", "botania/runic_altar", "botania/rune_turtle"],
          text=["The Terrestrial Agglomeration Plate makes Terrasteel with mana. Stage the ingredients shown by the "
                "recipe viewer on the plate and drop them with an Open Crate. Keep a buffer pool beside the plate's "
                "dedicated spreader, and aim another spreader from the flower line at the pool so it refills while "
                "ingredients are staged.",
                "A Hopperhock beside the plate collects the finished ingots. The plate's spreader keeps delivering "
                "mana while the Hopperhock handles collection."]),
    quest("imbued_slates", "Supply the Tier-Three Altar", -1.5, 6.5,
          item("bloodmagic:infusedslate", 4),
          after=["blood/third_tier", "blood/well"],
          optional=True,
          text=["A tier-three blood altar makes imbued slates. The Well of Suffering supplies life essence while "
                "you work, so keep its ritual running and the altar supplied with stone.",
                "Use a hopper or filtered item pipes to feed one stone at a time, then filter imbued slates from "
                "the altar into a chest. Keep the input and output routes separate so finished slates do not cycle "
                "back into the altar."]),
    *ENDGAME_QUESTS,
]

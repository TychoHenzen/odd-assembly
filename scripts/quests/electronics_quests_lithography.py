from quest_data import challenge, check, gate, item, quest, reward, route

QUESTS = [
    # Light
    quest("photoresist", "Photoresist", 0.75, 6, item("odd:photoresist_bucket"), after=["steam/latex", "mv/aluminium"],
          text=["Latex with silver dust in it reacts to light. Mix it in a GregTech mixer, or in a basin under a Create "
                "mixer. One bucket coats eight wafers.",
                "Your latex now goes into boards, cables, rubber and chips. If the tree taps cannot keep up, plant "
                "more jungle trees before you go on."]),
    route("coat_pool", "Dip Them", 2.75, 7.5, item("odd:resist_wafer", 8), after=["photoresist", "boule"],
          text="A pool of photoresist coats a wafer in three seconds. The pool from your circuit boards does it with "
               "another bucket: type dip wafers. It is quick to build, and the pool still empties by chance."),
    route("coat_spout", "Pour It On", 0, 7.5, [item("create:spout"), item("odd:resist_wafer", 8)],
          after=["photoresist", "boule"],
          text="A spout over a belt coats a wafer with exactly an eighth of a bucket and never wastes a drop. It needs "
               "pipes, a pump and rotation, and it fits into a line that already runs on belts."),
    gate("develop", "Developed Wafers", 0.5, 9, item("odd:developed_wafer", 8),
          after=["coat_pool", "coat_spout"], any_of=True,
         subtitle="Let there be light",
         text=["Throw coated wafers into clear water under strong light. Five seconds later the picture is there. The light "
               "level in the water has to be 12 or more.",
               "The sun does it for free, and stops in the evening. Glowstone or lamps around the pool work at all hours. "
               "In the dark a wafer just lies there. It does not spoil, and it does not tell you what is wrong either.",
               "A laser engraver takes nothing but developed wafers for its MV chips."]),
    challenge("litho_line", "Lithography", 0, 10.5, [check(), item("odd:developed_wafer", 32)], after=["develop"],
              icon="minecraft:glowstone",
              text=["Problem: coating and developing both happen in a pool, one wafer at a time, and wet and dry wafers look "
                    "the same to a hopper.",
                    "Let a stream help you. Wafers that drift through lit water for five seconds arrive finished. Water "
                    "flows eight blocks, so a bend or a second stream gives them the time. Only the end needs a hopper, "
                    "and a filter there sends the slow ones around again.",
                    "Or give each step its own pool: a turtle dips, drops into the second pool, waits and collects. This is "
                    "a program of a few lines, and dip.lua shows how to start.",
                    "Failure: one torch that burns down or one lamp without power, and the whole line fills with grey "
                    "wafers. Build a filter that can sound an alarm."],
              choice=[reward("minecraft:glowstone", 16), reward("create:spout", 1), reward("odd:photoresist_bucket", 2)]),
    gate("engraver", "Laser Engraver", 1.5, 10.75, item("gtceu:mv_laser_engraver"),
         after=["develop", "mv/mv_emitter", "mv/plunger", "mv/etched_rod"],
         text=["The engraver burns a circuit into a developed wafer through a coloured lens. The lens is not used up. "
               "It takes an electric piston, and a piston takes a forged plunger from a smithing table and an "
               "etched rod from an alchemy array.",
               "Ground gems make the first lenses. Ruby from crushed granite is red, emerald from gravel with an iron mesh is "
               "green, sapphire from crushed diorite is blue and a diamond is light blue."]),
    quest("chips", "Your First Chips", 1.5, 12.25, [item("gtceu:ilc_chip", 8), item("gtceu:ram_chip", 4)],
          after=["engraver"],
          text=["The red lens makes integrated logic circuits, and the green one makes memory. Cut the engraved wafer in a "
                "cutter for the chips.",
                "Follow one of them back: silicon, a drip in a cave, a furnace, tree sap with silver, sunlight in water "
                "and a laser with two runes in it. This is the most expensive square centimetre on your island."]),

    # Junctions
    gate("junction", "Doped Junctions", 3.25, 1.25, item("odd:doped_junction", 4),
         after=["lv/diode_ores", "botania/mana_pool", "botania/endoflame", "botania/wand"],
         text=["A diode is a crystal that lets current through one way, and mana is very good at telling a crystal what to do. "
               "Throw a small pile of gallium arsenide dust into a mana pool. It takes 4000 mana and gives four "
               "junctions, so mana makes the rare gallium go four times as far.",
               "A silicon wafer makes diodes without any mana, and the Diodes quest says how. The junction is the way "
               "to start when you have only a little gallium."]),
    quest("diodes", "Diodes", 3.25, 2.75, item("gtceu:diode", 8), after=["junction"],
          text=["One junction makes one diode with copper wire and glass, two if either the wire is annealed copper "
                "or the glass is polyethylene, and four if both are. The assembler takes all of these. The better "
                "recipe costs you a chemical reactor and saves three quarters of the gallium, which is the rarest "
                "thing in here.",
                "A plain silicon wafer needs no gallium and no mana. Put it in the assembler with four fine copper "
                "wires and polyethylene for two diodes, or with four fine annealed copper wires for four. The wafer "
                "is the cheaper route once you can make silicon."]),
    challenge("junction_line", "Mana on Tap", 3.25, 4.25, [check(), item("odd:doped_junction", 32)],
              after=["diodes"],
              icon="botania:mana_pool",
              text=["Problem: a pool hands out mana to anything that falls in, and takes in only what your flowers make.",
                    "A dropper over the pool and a hopper below it are enough for the items, because the pool changes them at "
                    "once. Hold the dropper with a comparator, which reads how full the pool is.",
                    "Work out the flow. Thirty-two junctions are eight piles and take 32000 mana, and a rune takes 5200 "
                    "for each craft. One pair of endoflames is no longer enough for both."]),
]

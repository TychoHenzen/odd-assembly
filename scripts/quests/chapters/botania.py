from quest_data import challenge, check, gate, item, quest, reward

TITLE = "Botania"
ICON = "botania:pure_daisy"
GROUP = "magic"
COMPACT_LAYOUT = True

QUESTS = [
    quest("fertilizer", "Floral Fertilizer", 0, 3, item("botania:fertilizer", 4),
          after=["island/logs"],
          text="Mystical flowers do not grow on an island in the void by themselves. Use floral fertilizer on grass "
               "and flowers of random colors appear. It is made of bone meal and any four dyes."),
    quest("apothecary", "Petal Apothecary", 2, 2.25, item("botania:apothecary_default"), after=["fertilizer"],
          text="Mystical flowers craft into petals. Fill the apothecary with water, throw in the petals of a recipe, "
               "and throw in a seed at the end."),
    quest("pure_daisy", "Pure Daisy", 4, 0.75, item("botania:pure_daisy"), after=["apothecary"],
          text="Four white petals make a pure daisy. It slowly changes the eight blocks around it."),
    quest("living", "Living Stone and Wood", 6, 0.75,
          [item("botania:livingrock", 16), item("botania:livingwood_log", 8)], after=["pure_daisy"],
          text="Put stone and logs around the pure daisy. Stone turns into livingrock and logs turn into livingwood. "
               "Almost everything in Botania is made of these two."),
    quest("wand", "Wand of the Forest", 8, 3.75, item("botania:twig_wand"), after=["living"],
          text="Use the wand to point mana spreaders, to see how much mana a block holds and to start the runic "
               "altar."),
    quest("endoflame", "Endoflame", 8, 0, item("botania:endoflame", 2), after=["living"],
          text="Endoflames burn coal and charcoal that lies on the ground near them and make mana from it. Plant them "
               "close to a mana spreader."),
    quest("mana_pool", "Mana Pool", 10, 1.5, [item("botania:mana_spreader"), item("botania:mana_pool")],
          after=["living", "island/flint_mesh"],
          text="A spreader takes mana from the flowers around it and shoots it at whatever you point it at. Point it "
               "at a mana pool to store the mana."),
    quest("infusion", "Mana Infusion", 12, 1.25,
          [item("botania:manasteel_ingot", 8), item("botania:mana_pearl"), item("botania:mana_diamond")],
          after=["mana_pool", "odd2/diamonds", "endoflame", "wand"],
          text="Throw iron, ender pearls and diamonds into a pool that holds enough mana."),
    quest("runic_altar", "Runic Altar", 14, 2.25, item("botania:runic_altar"), after=["infusion"],
          text="Throw the ingredients on the altar and point a mana spreader at it. When the altar has enough mana, "
               "throw one livingrock on it and click it with the wand."),
    quest("elemental_runes", "Elemental Runes", 16, 1.5,
          [item("botania:rune_water"), item("botania:rune_fire"), item("botania:rune_earth"),
           item("botania:rune_air")],
          after=["runic_altar", "lv/power"],
          text=["The runes of water, fire, earth and air are the first ones, and the later runes are made of them.",
                "Every MV emitter takes a rune of fire and a rune of air, because it sends. Every MV sensor takes a "
                "rune of water and a rune of earth, because it receives. One craft on the altar gives two runes."]),
    gate("brewed_vial", "Brewed Speed", 16.5, 3, [item("botania:brewery"), check()],
         after=["elemental_runes"],
         text=["Every MV pump takes a vial of the brew of speed, and the pack has no other recipe for it. "
               "Make vials of mana glass, point a mana spreader at the brewery, and put one vial, a nether wart, "
               "sugar and redstone dust into it. When the mana is there, the vial holds the brew. Tick this quest "
               "when one does.",
               "A hopper cannot fill the brewery, but a turtle can click the items into it one at a time, as it "
               "does with the runic altar. Give it a chest of vials, wart, sugar and redstone, a chest for the full "
               "vials, and a full mana pool behind the spreader. Every craft takes thousands of mana, so build the "
               "flowers first."]),
    quest("rune_turtle", "Automate the Runes", 18, 2.25, check(), after=["elemental_runes", "miniature/turtle"],
          text=["Hoppers and pipes cannot fill the runic altar, but a turtle can.",
                "Put the turtle next to the altar, facing it. Put a chest with supplies on top of the turtle and a "
                "chest for the runes below it. Put a block on each of the other three sides of the space above the "
                "altar, and one more on top of that space, because the runes jump up and would land out of reach. "
                "Point a mana spreader at the altar.",
                "Put a Wand of the Forest, livingrock, mana powder, manasteel ingots and the items of the rune into the "
                "supply chest, and leave one slot free. Open the turtle and type runes fire, runes air, runes water or "
                "runes earth. Add a number to stop after that many crafts, for example runes fire 10.",
                "One craft uses 5200 mana, so give the altar a full mana pool. Tick this quest when it runs."]),
    quest("orechid", "Ore from Mana", 18, 0, [item("botania:orechid"), item("gtceu:raw_garnierite", 4)],
          after=["elemental_runes"], shape="diamond", optional=True,
          text=["The orechid turns stone around it into ore, for 17500 mana each. In this pack it grows thirteen ores of "
                "GregTech on plain stone: bauxite, galena, garnierite, chromite, molybdenite, cinnabar, cooperite and more. "
                "On deepslate it grows the ores you know.",
                "Garnierite holds nickel for your coils, chromite is the best source of chromium, and cooperite has platinum "
                "in it. No sieve gives any of these three."]),
    challenge("orechid_mine", "A Quarry of One Flower", 20, 0, [check(), item("gtceu:raw_chromite", 8)],
              after=["orechid", "miniature/turtle"], icon="botania:orechid",
              text=["Problem: the flower fills the stone around it with ore and then has nothing left to do. Something has to "
                    "mine the ore and leave the stone.",
                    "A cobblestone generator with a smelter behind it gives the stone. A turtle can look at a block before it "
                    "digs, so it is good at telling ore from stone. A Create drill takes both and is good enough if stone "
                    "costs you nothing.",
                    "The mana is the real price. Sixty ores empty a full mana pool, so more flowers of the burning kind come "
                    "first."],
              choice=[reward("botania:endoflame", 4), reward("botania:mana_spreader", 2), reward("gtceu:raw_cooperite", 4)]),
]

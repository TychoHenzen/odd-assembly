from quest_data import item, quest

TITLE = "7. Botania"
ICON = "botania:pure_daisy"
GROUP = "milestone1"

QUESTS = [
    quest("fertilizer", "Floral Fertilizer", 0, 0, item("botania:fertilizer", 4),
          text="Mystical flowers do not grow on an island in the void by themselves. Use floral fertilizer on grass "
               "and flowers of random colors appear. It is made of bone meal and any four dyes."),
    quest("apothecary", "Petal Apothecary", 2, 0, item("botania:apothecary_default"), after=["fertilizer"],
          text="Mystical flowers craft into petals. Fill the apothecary with water, throw in the petals of a recipe, "
               "and throw in a seed at the end."),
    quest("pure_daisy", "Pure Daisy", 4, 0, item("botania:pure_daisy"), after=["apothecary"],
          text="Four white petals make a pure daisy. It slowly changes the eight blocks around it."),
    quest("living", "Living Stone and Wood", 6, 0,
          [item("botania:livingrock", 16), item("botania:livingwood_log", 8)], after=["pure_daisy"],
          text="Put stone and logs around the pure daisy. Stone turns into livingrock and logs turn into livingwood. "
               "Almost everything in Botania is made of these two."),
    quest("wand", "Wand of the Forest", 6, -1.5, item("botania:twig_wand"), after=["living"],
          text="Use the wand to point mana spreaders, to see how much mana a block holds and to start the runic "
               "altar."),
    quest("endoflame", "Endoflame", 8, -1.5, item("botania:endoflame", 2), after=["living"],
          text="Endoflames burn coal and charcoal that lies on the ground near them and make mana from it. Plant them "
               "close to a mana spreader."),
    quest("mana_pool", "Mana Pool", 8, 0, [item("botania:mana_spreader"), item("botania:mana_pool")],
          after=["living"],
          text="A spreader takes mana from the flowers around it and shoots it at whatever you point it at. Point it "
               "at a mana pool to store the mana."),
    quest("infusion", "Mana Infusion", 10, 0,
          [item("botania:manasteel_ingot", 8), item("botania:mana_pearl"), item("botania:mana_diamond")],
          after=["mana_pool"],
          text="Throw iron, ender pearls and diamonds into a pool that holds enough mana."),
    quest("runic_altar", "Runic Altar", 12, 0, item("botania:runic_altar"), after=["infusion"],
          text="Throw the ingredients on the altar and point a mana spreader at it. When the altar has enough mana, "
               "throw one livingrock on it and click it with the wand."),
    quest("elemental_runes", "Elemental Runes", 14, 0,
          [item("botania:rune_water"), item("botania:rune_fire"), item("botania:rune_earth"),
           item("botania:rune_air")],
          after=["runic_altar"],
          text=["The runes of water, fire, earth and air are the first ones, and the later runes are made of them.",
                "Hoppers and pipes cannot fill the altar. To automate it, let a dropper or a turtle drop the "
                "ingredients on it, let a dispenser click it with a Wand of the Forest, and let a Hopperhock flower "
                "pick up the rune."]),
]

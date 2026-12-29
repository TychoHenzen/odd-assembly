from test_checks_shared import Rule, Slot, factory, need, types, unittest


class FactoryTestMainTests1(unittest.TestCase):
    def flower_reach(self, stone):
        """A flower that turns stone into one of two kinds by chance, and a hull that takes stone in the slot."""
        rules = [Rule("flower/forest", [need("t:flower"), Slot(("t:stone",), 1, True)], [("t:forest", 1)]),
                 Rule("flower/plains", [need("t:flower"), Slot(("t:stone",), 1, True)], [("t:plains", 1)]),
                 Rule("hull", [stone, Slot(("t:plate",), 4, True)], [("t:hull", 1)])]
        kinds = {"flower/forest": "botania:marimorphosis", "flower/plains": "botania:marimorphosis",
                 "hull": "gtceu:assembler"}
        return types.SimpleNamespace(rules=rules, kinds=kinds)

    def test_a_recipe_type_that_only_gives_chances_counts_what_the_factory_uses_up_of_it(self):
        # The marimorphosis has no price, so demand() holds no craft of it. Each stone in a hull is one (#31).
        flower = {"botania:marimorphosis"}
        reach = self.flower_reach(Slot(("t:forest", "t:plains"), 1, True))
        self.assertEqual(factory.chance_crafts(reach, flower, {"hull": 66}), 66)
        self.assertEqual(factory.chance_crafts(reach, flower, {}), 0)
        # A type with a price counts its own crafts, so nothing is added for it.
        self.assertEqual(factory.chance_crafts(reach, {"gtceu:assembler"}, {"hull": 66}), 0)

    def test_a_slot_that_plain_stone_also_fits_or_that_keeps_the_block_needs_no_flower(self):
        flower = {"botania:marimorphosis"}
        for stone in (Slot(("t:forest", "t:stone"), 1, True), Slot(("t:forest",), 1, False)):
            self.assertEqual(factory.chance_crafts(self.flower_reach(stone), flower, {"hull": 66}), 0)

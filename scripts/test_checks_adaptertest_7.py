# ruff: noqa: F401,F811

from test_checks_shared import unittest
from test_checks_support_adaptertest import AdapterTestFixture


class AdapterTestPart7(AdapterTestFixture, unittest.TestCase):
    def test_the_entropy_manipulator_stays_in_the_hand_and_uses_up_what_it_works_on(self):
        # E1: the manipulator is a gate only when the checks read its recipes.
        slots, made = self.adapt({
            "type": "ae2:entropy", "mode": "heat", "input": {"block": {"id": "a:wire"}},
            "output": {"block": {"id": "a:stone"}, "drops": [{"item": "a:gem"}]}})
        self.assertEqual((self.kept(slots), self.used(slots)), ({"ae2:entropy_manipulator": 1}, {"a:dust": 1}))
        self.assertEqual(made, [("a:stone", 1), ("a:gem", 1)])
        slots, made = self.adapt({"type": "ae2:entropy", "mode": "cool", "input": {"fluid": {"id": "a:water"}},
                                  "output": {"fluid": {"id": "a:slime"}}})
        self.assertEqual(self.used(slots), {"fluid:a:water": 1000})
        self.assertEqual(made, [("fluid:a:slime", 1000)])

    def test_an_ingredient_that_asks_for_one_brew_reads_as_that_brew(self):
        # The item ID of a vial alone cannot tell two brews apart, and an MV pump takes the brew of speed (#31).
        wanted = {"type": "forge:partial_nbt", "item": "botania:brew_vial", "nbt": '{brewKey:"botania:speed"}'}
        self.assertEqual(self.reader().slot(wanted).options, ("botania:brew_vial[botania:speed]",))
        self.assertEqual(self.reader().slot({"item": "botania:brew_vial"}).options, ("botania:brew_vial",))

    def test_the_brewery_fills_a_vial_or_a_flask_with_the_brew(self):
        self.assertEqual([made for _, made in self.adapted(self.SPEED)], [
            [("botania:brew_vial[botania:speed]", 1)], [("botania:brew_flask[botania:speed]", 1)]])

    def test_the_brewery_needs_mana_and_an_empty_vial_besides_the_ingredients(self):
        slots = self.adapted(self.SPEED)[0][0]
        self.assertEqual(self.kept(slots), {"botania:brewery": 1, "@mana": 1})
        self.assertEqual(self.used(slots), {"botania:vial": 1, "minecraft:nether_wart": 1, "minecraft:sugar": 1})

"""The pack check tells two Botania brews apart, which the item ID of a vial alone cannot. test_checks.py
imports BrewReadingTest, so `python scripts/test_checks.py` runs these too.
"""
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

from checks.adapter import Context  # noqa: E402
from checks.recipes import ADAPTERS  # noqa: E402
from checks.rules import Reader  # noqa: E402

SPEED = {"type": "botania:brew", "brew": "botania:speed",
         "ingredients": [{"item": "minecraft:nether_wart"}, {"item": "minecraft:sugar"}]}


class BrewReadingTest(unittest.TestCase):
    def setUp(self):
        exports = types.SimpleNamespace(items=set(), fluids=set(), block_items={}, item_tags={}, fluid_tags={},
                                        block_tags={})
        self.read = Reader(exports)

    def test_an_ingredient_that_asks_for_one_brew_reads_as_that_brew(self):
        wanted = {"type": "forge:partial_nbt", "item": "botania:brew_vial", "nbt": '{brewKey:"botania:speed"}'}
        self.assertEqual(self.read.slot(wanted).options, ("botania:brew_vial[botania:speed]",))
        self.assertEqual(self.read.slot({"item": "botania:brew_vial"}).options, ("botania:brew_vial",))

    def test_the_brewery_fills_a_vial_or_a_flask_with_the_brew(self):
        found = list(ADAPTERS["botania:brew"](SPEED, Context(self.read, {}, ADAPTERS)))
        self.assertEqual([made for _, made in found], [
            [("botania:brew_vial[botania:speed]", 1)], [("botania:brew_flask[botania:speed]", 1)]])

    def test_the_brewery_needs_mana_and_an_empty_vial_besides_the_ingredients(self):
        slots = next(iter(ADAPTERS["botania:brew"](SPEED, Context(self.read, {}, ADAPTERS))))[0]
        self.assertEqual({slot.options[0] for slot in slots if not slot.consumed}, {"botania:brewery", "@mana"})
        self.assertEqual({slot.options[0] for slot in slots if slot.consumed},
                         {"botania:vial", "minecraft:nether_wart", "minecraft:sugar"})

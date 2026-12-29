"""Tests that replaced hand recipes and dirt routes stay gone."""
import unittest

from checks import world
from form_fixtures import script


class FormPartsTest(unittest.TestCase):
    def test_dirt_comes_from_a_barrel_and_nothing_else(self):
        # E1: composting is a gate only when the ways around the barrel are gone.
        text = script("nihilo.js")
        self.assertIn("event.remove({ id: 'exnihilosequentia:sifting/ens_dirt' })", text)
        self.assertIn("event.remove({ id: 'gtceu:macerator/dirt_from_bio_chaff' })", text)
        self.assertEqual(world.START["minecraft:dirt"], 81)
        self.assertNotIn("minecraft:dirt", [key for key, amount in world.START.items() if amount == world.ENDLESS])

    def test_the_hand_recipes_the_script_replaces_stay_gone(self):
        # Keeps: the crystal bed has no shaped recipe, so the dirt block cannot be skipped.
        self.assertNotIn("event.shaped('odd:crystal_bed'", script("lychee.js"))
        self.assertIn("event.recipes.gtceu.assembler('odd:crystal_bed')", script("lychee.js"))

"""Tests of the scripts of AE2's charger, its crafts in water and the entropy manipulator."""
import re
import unittest

import form_scripts
from form_fixtures import script

FORMS_SCRIPT = "ae2_forms.js"
# The parts of the three forms. A second maker in another script would be a way around the form.
PARTS = ("appflux:charged_redstone", "ae2:fluix_crystal", "ae2:smooth_sky_stone_block")
# The recipes that made the parts without the form.
REMOVED = ("advanced_ae:chargedredstone", "create:mixing/compat/ae2/fluix_crystal", "advanced_ae:fluixcrystals",
           "advanced_ae:fluixcrystalfromdust", "ae2:smelting/smooth_sky_stone_block",
           "ae2:entropy/cool/grass_block_dirt")


class Ae2FormsTest(unittest.TestCase):
    def test_the_charger_makes_charged_redstone_from_a_dust(self):
        # E1: charged redstone is the part of the charger.
        text = script(FORMS_SCRIPT)
        recipe = re.search(r"type: 'ae2:charger',(.*?)\}\)\.id\('odd:charger/charged_redstone'\)", text, re.S)
        self.assertIsNotNone(recipe)
        self.assertIn("ingredient: { tag: 'forge:dusts/redstone' }", recipe.group(1))
        self.assertIn("result: { item: 'appflux:charged_redstone' }", recipe.group(1))

    def test_every_processor_takes_charged_redstone_as_its_filling(self):
        text = " ".join(script("ae2.js").split())
        self.assertIn("`ae2:printed_${kind}_processor`, 'appflux:charged_redstone')", text)
        self.assertNotIn("_processor`, '#forge:dusts/redstone')", text)

    def test_the_controller_takes_smooth_sky_stone_and_a_heated_block_makes_it(self):
        # E1: the entropy manipulator is the only way to smooth sky stone.
        self.assertIn("S: { item: 'ae2:smooth_sky_stone_block' }", script("ae2.js"))
        text = script(FORMS_SCRIPT)
        recipe = re.search(r"type: 'ae2:entropy',(.*?)\}\)\.id\('odd:entropy/smooth_sky_stone'\)", text, re.S)
        self.assertIsNotNone(recipe)
        self.assertIn("mode: 'heat'", recipe.group(1))
        self.assertIn("input: entropyBlock('ae2:sky_stone_block')", recipe.group(1))
        self.assertIn("output: entropyBlock('ae2:smooth_sky_stone_block')", recipe.group(1))

    def test_every_recipe_that_went_around_a_form_is_removed(self):
        text = script(FORMS_SCRIPT)
        for recipe in REMOVED:
            self.assertIn(f"event.remove({{ id: '{recipe}' }})", text, recipe)

    def test_no_script_but_the_forms_script_makes_a_part_of_the_three(self):
        for part in PARTS:
            for name in ("ae2.js", "create.js", "lychee.js", "nihilo.js", "electronics.js", "botania.js"):
                made = [s for s in form_scripts.statements(script(name)) if form_scripts.makes_item(s, part)]
                self.assertEqual(made, [], f"{name} makes {part}")

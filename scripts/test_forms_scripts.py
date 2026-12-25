"""Tests that each part of a form has one maker, in the form's own recipe type, and a recipe that needs it."""
import os
import re
import unittest

from checks import forms, world
from form_fixtures import ROOT, script

SCRIPTS = os.path.join(ROOT, "kubejs", "server_scripts")
# The script that makes each part. A second maker would be a way around the form.
MADE = {"glass_wool": "nihilo.js", "plant_fibre": "nihilo.js", "molten_resin": "nihilo.js",
        "salt_crust": "nihilo.js", "carbon_sheet": "lychee.js"}
OUTPUTS = ("itemOutputs", "outputFluids", "result", "output:", "lycheeDrop", "fluidResult")


def makes(line, part):
    """Whether the line names odd:<part> next to a word that puts an item out."""
    return f"odd:{part}" in line and any(word in line for word in OUTPUTS)


def lines_making(part, name):
    return [line for line in script(name).splitlines() if makes(line, part)]


class FormScriptsTest(unittest.TestCase):
    def test_the_six_recipes_each_make_their_part_in_their_own_form(self):
        # E1: one recipe of each form makes the part, and the type is the form's own.
        text = script("nihilo.js")
        makers = {"hammer": ("exnihilosequentia:crushing", "odd:glass_wool"),
                  "crook": ("exnihilosequentia:harvest", "odd:plant_fibre"),
                  "crucible": ("exnihilosequentia:melting", "odd:molten_resin"),
                  "barrel solidifying": ("exnihilosequentia:solidifying", "odd:salt_crust")}
        for form, (kind, part) in makers.items():
            self.assertIn(kind, forms.FORMS[form])
            block = re.search(r"event\.custom\(\{\s*type: '" + re.escape(kind) + r"'(.*?)\}\)\.id\('odd:nihilo/",
                              text, re.S)
            self.assertIsNotNone(block, form)
            self.assertIn(part, block.group(1), form)
        anvil = script("lychee.js")
        self.assertIn("landing_block: 'minecraft:coal_block'", anvil)
        self.assertIn("lycheeDrop('odd:carbon_sheet', 8)", anvil)

    def test_no_other_script_makes_a_part_of_a_form(self):
        for part, maker in MADE.items():
            for name in [name for name in sorted(os.listdir(SCRIPTS)) if name != maker]:
                self.assertEqual(lines_making(part, name), [], f"{name} makes odd:{part}")

    def test_each_part_goes_into_a_recipe_that_a_machine_or_a_circuit_needs(self):
        consumers = {"odd:glass_wool": ("blood_magic.js", 1), "odd:plant_fibre": ("blood_magic.js", 2),
                     "odd:molten_resin": ("blood_magic.js", 1), "odd:salt_crust": ("ae2.js", 1),
                     "odd:carbon_sheet": ("create.js", 1), "allthecompressed:dirt_2x": ("lychee.js", 1)}
        for part, (name, least) in consumers.items():
            self.assertGreaterEqual(script(name).count(part) + script(name).count(part.split(":")[1]), least, part)
        self.assertIn("S: 'odd:plant_fibre'", script("blood_magic.js"))
        self.assertIn("'2x odd:plant_fibre'", script("blood_magic.js"))
        self.assertIn("F: { item: 'odd:carbon_sheet' }", script("create.js"))
        self.assertIn("'allthecompressed:dirt_2x'", script("lychee.js"))

    def test_dirt_comes_from_a_barrel_and_nothing_else(self):
        # E1: composting is a gate only when the ways around the barrel are gone.
        text = script("nihilo.js")
        self.assertIn("event.remove({ id: 'exnihilosequentia:sifting/ens_dirt' })", text)
        self.assertIn("event.remove({ id: 'gtceu:macerator/dirt_from_bio_chaff' })", text)
        self.assertEqual(world.START["minecraft:dirt"], 55)
        self.assertNotIn("minecraft:dirt", [key for key, amount in world.START.items() if amount == world.ENDLESS])

    def test_the_hand_recipes_the_script_replaces_stay_gone(self):
        # Keeps: the crystal bed has no shaped recipe, so the dirt block cannot be skipped.
        self.assertNotIn("event.shaped('odd:crystal_bed'", script("lychee.js"))
        self.assertIn("event.recipes.gtceu.assembler('odd:crystal_bed')", script("lychee.js"))

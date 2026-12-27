"""Tests that each part of a form has one maker, in the form's own recipe type, and a recipe that needs it."""
import os
import re
import unittest

import form_scripts
from checks import forms, world
from form_fixtures import ROOT, script

SCRIPTS = os.path.join(ROOT, "kubejs", "server_scripts")
# The script that makes each part. A second maker would be a way around the form.
MADE = {"glass_wool": "nihilo.js", "plant_fibre": "nihilo.js", "molten_resin": "nihilo.js",
        "salt_crust": "nihilo.js", "carbon_sheet": "lychee.js"}


def making(part, name):
    """The statements of one script that put out odd:<part>."""
    return [statement for statement in form_scripts.statements(script(name)) if form_scripts.makes(statement, part)]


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
                self.assertEqual(making(part, name), [], f"{name} makes odd:{part}")

    def test_the_maker_of_each_part_is_found_in_its_own_script(self):
        for part, maker in MADE.items():
            self.assertTrue(making(part, maker), f"{maker} does not make odd:{part}")

    def test_a_recipe_of_any_kind_that_puts_a_part_out_is_a_maker(self):
        made = ["event.shaped('odd:plant_fibre', ['AB'], { A: 'x', B: 'y' })",
                "event.shapeless('2x odd:glass_wool', ['minecraft:glass'])",
                "event.smelting('odd:salt_crust', 'minecraft:sand')",
                "event.stonecutting('odd:carbon_sheet', 'minecraft:coal_block')",
                "event.recipes.gtceu.assembler('x').itemOutputs(\n 'odd:plant_fibre'\n)",
                "event.custom({ type: 't', result: { item: 'odd:salt_crust' } })"]
        for text in made:
            statement = next(form_scripts.statements(text))
            part = next(part for part in MADE if f"odd:{part}" in text)
            self.assertTrue(form_scripts.makes(statement, part), text)

    def test_a_recipe_that_only_takes_a_part_in_is_not_a_maker(self):
        text = "event.recipes.gtceu.assembler('x')\n.itemInputs('2x odd:glass_wool')\n.itemOutputs('minecraft:glass')"
        self.assertEqual([form_scripts.makes(s, "glass_wool") for s in form_scripts.statements(text)], [False])
        self.assertFalse(form_scripts.makes("event.shaped(arm, ['G'], { G: 'odd:plant_fibre' })", "plant_fibre"))

    def test_each_part_goes_into_a_recipe_that_a_machine_or_a_circuit_needs(self):
        consumers = {"odd:glass_wool": ("blood_magic.js", 1), "odd:plant_fibre": ("blood_magic.js", 2),
                     "odd:molten_resin": ("blood_magic.js", 1), "odd:salt_crust": ("ae2.js", 1),
                     "odd:carbon_sheet": ("create.js", 1), "allthecompressed:dirt_2x": ("lychee.js", 1)}
        for part, (name, least) in consumers.items():
            self.assertGreaterEqual(script(name).count(part) + script(name).count(part.split(":")[1]), least, part)
        self.assertIn("S: 'odd:plant_fibre'", script("blood_magic.js"))
        self.assertIn("'2x odd:plant_fibre'", script("blood_magic.js"))
        self.assertIn("F: { item: 'odd:carbon_sheet' }", script("create.js"))
        self.assertIn("'2x allthecompressed:dirt_2x'", script("lychee.js"))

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

    def test_the_four_gregtech_forms_feed_the_phenolic_board_line(self):
        text = script("mv_machine_gates.js")
        expected = {
            "brewery": "odd:brewery_mash",
            "fermenter": "odd:fermented_mash",
            "gas_collector": "odd:collected_air",
            "air_scrubber": "odd:scrubbed_air",
        }
        for machine, output in expected.items():
            with self.subTest(machine):
                self.assertIn(f"event.recipes.gtceu.{machine}('odd:{output.split(':')[1]}'", text)
                self.assertIn(f".outputFluids('{output} 100')", text)
        self.assertIn(".itemInputs('minecraft:oak_log')", text)
        self.assertIn(".itemInputs('gtceu:fluid_filter')", text)
        self.assertIn(".itemInputs('gtceu:charcoal_dust')", text)
        board = script("blood_magic.js")
        steps = [
            ("fibre", "gtceu:glue", 100, "2x odd:smoked_sawdust", "2x odd:phenolic_board_fibre"),
            ("bonded", "odd:molten_resin", 250, "2x odd:phenolic_board_fibre",
             "2x odd:phenolic_board_bonded"),
            ("fermented", "odd:fermented_mash", 100, "2x odd:phenolic_board_bonded",
             "2x odd:phenolic_board_fermented"),
            ("", "odd:scrubbed_air", 100, "2x odd:phenolic_board_fermented",
             "2x gtceu:phenolic_circuit_board"),
        ]
        for suffix, fluid, amount, ingredient, output in steps:
            recipe = "odd:phenolic_board" + (f"_{suffix}" if suffix else "")
            match = re.search(r"event\.recipes\.gtceu\.assembler\('" + re.escape(recipe) +
                              r"'\)(.*?)(?=event\.recipes|$)", board, re.S)
            with self.subTest(recipe=recipe):
                self.assertIsNotNone(match, recipe)
                statement = match.group(1)
                self.assertIn(f".inputFluids('{fluid} {amount}')", statement)
                self.assertEqual(statement.count(".inputFluids("), 1)
                self.assertIn(ingredient, statement)
                self.assertIn(f".itemOutputs('{output}')", statement)
                self.assertIn(".EUt(16)", statement)
        with open(os.path.join(ROOT, "kubejs", "startup_scripts", "parts.js"), encoding="utf-8") as file:
            parts = file.read()
        for part in ("phenolic_board_fibre", "phenolic_board_bonded", "phenolic_board_fermented"):
            self.assertIn(f"event.create('odd:{part}')", parts)

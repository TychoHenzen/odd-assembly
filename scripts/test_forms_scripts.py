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
        "salt_crust": "nihilo.js", "carbon_sheet": "lychee.js", "mv_grit": "create.js",
        "mv_compacted_core": "create.js", "mv_pressed_core": "create.js", "mv_blended_core": "create.js",
        "oiled_bearing": "alchemy.js",
        "etched_rod": "alchemy.js", "cut_gasket": "alchemy.js",
        "packed_core_lid": "machine_gates.js", "canned_core_corner": "machine_gates.js",
        "core_steam": "machine_gates.js"}


def making(part, name):
    """The statements of one script that put out odd:<part>."""
    return [statement for statement in form_scripts.statements(script(name)) if form_scripts.makes(statement, part)]


class FormScriptsTest(unittest.TestCase):
    def test_each_of_the_ex_nihilo_recipes_makes_its_part_in_its_own_form(self):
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

    def test_each_station_of_blood_magic_makes_its_part_in_a_recipe_of_its_own_type(self):
        for form, part in (("alchemy table", "oiled_bearing"), ("alchemy array", "etched_rod"),
                           ("reaction chamber", "cut_gasket")):
            (kind,) = forms.FORMS[form]
            (maker,) = making(part, "alchemy.js")
            self.assertIn(f"type: '{kind}'", maker, form)

    def test_the_three_gregtech_machines_make_their_core_parts(self):
        recipes = {"packer": "odd:packed_core_lid", "fluid_heater": "odd:core_steam",
                   "canner": "odd:canned_core_corner"}
        for form, part in recipes.items():
            statements = making(part.split(":")[-1], "machine_gates.js")
            self.assertEqual(len(statements), 1, form)
            self.assertIn(f"event.recipes.gtceu.{form}(", statements[0])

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

    def test_the_two_core_parts_are_placeable_field_blocks(self):
        with open(os.path.join(ROOT, "kubejs", "startup_scripts", "blocks.js"), encoding="utf-8") as file:
            blocks = file.read()
        for part in ("packed_core_lid", "canned_core_corner"):
            self.assertIn(f"block(\x27{part}\x27", blocks)

    def test_each_new_machine_part_is_required_by_its_machine_core(self):
        with open(os.path.join(ROOT, "scripts", "gen_fields.py"), encoding="utf-8") as source:
            fields = source.read()
        for part in ("odd:packed_core_lid", "odd:canned_core_corner"):
            self.assertIn(part, fields)

    def test_each_part_goes_into_a_recipe_that_a_machine_or_a_circuit_needs(self):
        consumers = {"odd:glass_wool": ("blood_magic.js", 1), "odd:plant_fibre": ("blood_magic.js", 2),
                     "odd:molten_resin": ("blood_magic.js", 1), "odd:salt_crust": ("ae2.js", 1),
                     "odd:carbon_sheet": ("create.js", 1), "allthecompressed:dirt_2x": ("lychee.js", 1),
                     "odd:mv_grit": ("create.js", 1), "odd:mv_compacted_core": ("create.js", 1),
                     "odd:mv_pressed_core": ("create.js", 1), "odd:mv_blended_core": ("create.js", 1)}
        for part, (name, least) in consumers.items():
            self.assertGreaterEqual(script(name).count(part) + script(name).count(part.split(":")[1]), least, part)
        # The pump has no grid recipe since it also takes a gasket and a brew, so only the assembler takes fibre.
        self.assertNotIn("event.shaped('gtceu:mv_electric_pump'", script("blood_magic.js"))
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

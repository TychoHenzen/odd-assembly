# ruff: noqa: F401,F811
from test_checks_shared import HERE, factory, os, re, server_scripts
from test_checks_shared import unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart11(ReferenceTestFixture, unittest.TestCase):
    def test_the_four_gregtech_forms_make_their_gate_fluids(self):
        text = server_scripts()["mv_machine_gates.js"]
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

    def test_phenolic_board_steps_each_take_one_fluid_at_lv(self):
        board = server_scripts()["phenolic_boards.js"]
        steps = [
            ("odd:phenolic_board_fibre", "gtceu:glue", 100, "2x odd:smoked_sawdust", "2x odd:phenolic_board_fibre"),
            ("odd:phenolic_board_bonded", "odd:molten_resin", 250, "2x odd:phenolic_board_fibre",
             "2x odd:phenolic_board_bonded"),
            ("odd:phenolic_board_fermented", "odd:fermented_mash", 100, "2x odd:phenolic_board_bonded",
             "2x odd:phenolic_board_fermented"),
            ("odd:phenolic_board", "odd:scrubbed_air", 100, "2x odd:phenolic_board_fermented",
             "2x gtceu:phenolic_circuit_board"),
        ]
        for recipe, fluid_id, amount, ingredient, output in steps:
            match = re.search(r"event\.recipes\.gtceu\.assembler\('" + re.escape(recipe) +
                              r"'\)(.*?)(?=event\.recipes|$)", board, re.S)
            with self.subTest(recipe=recipe):
                self.assertIsNotNone(match, recipe)
                statement = match.group(1)
                self.assertIn(f".inputFluids('{fluid_id} {amount}')", statement)
                self.assertEqual(statement.count(".inputFluids("), 1)
                self.assertIn(ingredient, statement)
                self.assertIn(f".itemOutputs('{output}')", statement)
                self.assertIn(".EUt(16)", statement)

    def test_the_three_intermediate_phenolic_parts_are_registered(self):
        path = os.path.join(os.path.dirname(HERE), "kubejs", "startup_scripts", "mv_board_parts.js")
        with open(path, encoding="utf-8") as file:
            parts = file.read()
        for part in ("phenolic_board_fibre", "phenolic_board_bonded", "phenolic_board_fermented"):
            self.assertIn(f"event.create('odd:{part}')", parts)

    def test_hv_emitters_and_sensors_take_the_seasonal_runes(self):
        script = server_scripts()["botania.js"]
        for part_name, runes in (
                ("emitter", ("botania:rune_spring", "botania:rune_summer")),
                ("sensor", ("botania:rune_autumn", "botania:rune_winter"))):
            remove = f"event.remove({{ output: 'gtceu:hv_{part_name}' }})"
            recipe = f"gtceu.assembler('odd:hv_{part_name}')"
            self.assertEqual(script.count(remove), 1)
            self.assertLess(script.index(remove), script.index(recipe))
            section = script[script.index(remove):script.index(recipe) + 500]
            for rune in runes:
                self.assertIn(rune, section)
        self.assertIn("'botania:rune_fire', 'botania:rune_air'", script)
        self.assertIn("'botania:rune_water', 'botania:rune_earth'", script)

    def test_every_plastic_board_recipe_takes_a_reinforced_slate(self):
        script = server_scripts()["plastic_boards.js"]
        remove = "event.remove({ output: 'gtceu:plastic_circuit_board' })"
        self.assertEqual(script.count(remove), 1)
        self.assertIn("'bloodmagic:reinforcedslate'", script)
        self.assertIn("'8x #forge:foils/copper'", script)
        self.assertIn("'#forge:sulfuric_acid 500'", script)
        self.assertIn("'2x gtceu:plastic_circuit_board'", script)
        self.assertIn("['chemical_reactor', 'large_chemical_reactor']", script)
        for material in ("polyethylene", "polyvinyl_chloride", "polybenzimidazole",
                         "polytetrafluoroethylene"):
            self.assertIn(material, script)
            self.assertIn("`2x #forge:plates/${plastic}`", script)

    def test_the_four_gregtech_machine_gates_count_their_recipe_types(self):
        from checks import forms
        expected = {
            "steam forge hammer": "gtceu:forge_hammer",
            "steam rock crusher": "gtceu:rock_breaker",
            "coke oven": "gtceu:coke_oven",
            "pyrolyse oven": "gtceu:pyrolyse_oven",
        }
        for form, recipe_type in expected.items():
            self.assertEqual(forms.GREGTECH_MACHINES[form], {recipe_type})

        self.assertEqual(factory.REST["ae2:pattern_provider"], 16)
        self.assertEqual(factory.REST["gtceu:mv_buffer"], 12)

import importlib
import os
import types
import unittest

import check_pack
from test_hv import HERE


class PlasticEtchingTest(unittest.TestCase):
    def recipe(self, items):
        return {
            "id": "gtceu:chemical_reactor/plastic_printed_circuit_board",
            "json": {
                "inputs": {"item": [
                    {"content": {"type": "gtceu:sized", "count": 1, "ingredient": {"item": item}}}
                    for item in items]},
                "outputs": {"item": [
                    {"content": {"type": "gtceu:sized", "count": 1,
                                 "ingredient": {"item": "gtceu:plastic_printed_circuit_board"}}}]}
            }
        }

    def problems(self, recipes):
        return check_pack.plastic_etching_problems(types.SimpleNamespace(recipes=recipes))

    def epoxy_recipe(self, output, items):
        return {
            "id": "gtceu:assembler/epoxy_board",
            "json": {
                "inputs": {"item": [
                    {"content": {"type": "gtceu:sized", "count": 1, "ingredient": {"item": item}}}
                    for item in items]},
                "outputs": {"item": [
                    {"content": {"type": "gtceu:sized", "count": 1,
                                 "ingredient": {"item": output}}}]}
            }
        }

    def epoxy_problems(self, recipes):
        return check_pack.epoxy_board_problems(types.SimpleNamespace(recipes=recipes))

    def test_every_final_plastic_etching_recipe_takes_a_bare_board_and_no_slate(self):
        recipe = self.recipe(("gtceu:plastic_circuit_board", "gtceu:silver_foil", "odd:glass_wool"))
        self.assertEqual(self.problems([recipe]), [])

    def test_rejects_a_plastic_etching_recipe_that_takes_a_slate(self):
        recipe = self.recipe(("gtceu:plastic_circuit_board", "bloodmagic:reinforcedslate"))
        self.assertEqual(self.problems([recipe]), [
            "the plastic printed-board recipe gtceu:chemical_reactor/plastic_printed_circuit_board takes a slate"
        ])

    def test_rejects_a_plastic_etching_recipe_without_a_bare_board(self):
        recipe = self.recipe(("gtceu:silver_foil", "odd:glass_wool"))
        self.assertEqual(self.problems([recipe]), [
            "the plastic printed-board recipe gtceu:chemical_reactor/plastic_printed_circuit_board "
            "does not take a bare plastic board"
        ])

    def test_requires_a_final_plastic_etching_recipe(self):
        self.assertEqual(self.problems([]), ["no recipe etches a plastic board into a plastic printed board"])

    def test_every_epoxy_board_route_uses_the_slate_only_before_etching(self):
        bare = self.epoxy_recipe("gtceu:epoxy_circuit_board", ("bloodmagic:infusedslate", "gtceu:gold_foil"))
        printed = self.epoxy_recipe("gtceu:epoxy_printed_circuit_board",
                                    ("gtceu:epoxy_circuit_board", "gtceu:silver_foil"))
        self.assertEqual(self.epoxy_problems([bare, printed]), [])

    def test_rejects_epoxy_board_routes_that_skip_or_repeat_the_slate(self):
        bare = self.epoxy_recipe("gtceu:epoxy_circuit_board", ("gtceu:gold_foil",))
        printed = self.epoxy_recipe("gtceu:epoxy_printed_circuit_board",
                                    ("gtceu:epoxy_circuit_board", "bloodmagic:infusedslate"))
        printed_bypass = self.epoxy_recipe("gtceu:epoxy_printed_circuit_board", ("gtceu:silver_foil",))
        self.assertEqual(self.epoxy_problems([bare, printed, printed_bypass]), [
            "the bare epoxy board recipe gtceu:assembler/epoxy_board does not take an imbued slate",
            "the printed epoxy board recipe gtceu:assembler/epoxy_board takes a slate",
            "the printed epoxy board recipe gtceu:assembler/epoxy_board does not take a bare epoxy board",
        ])

    def test_requires_bare_and_printed_epoxy_board_recipes(self):
        self.assertEqual(self.epoxy_problems([]), [
            "no recipe makes a bare epoxy circuit board",
            "no recipe etches an epoxy board into a printed epoxy board",
        ])

    def test_epoxy_uses_one_imbued_slate_for_two_bare_boards(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "server_scripts", "blood_magic.js"), encoding="utf-8") as file:
            script = file.read()
        self.assertIn("event.remove({ output: 'gtceu:epoxy_circuit_board' })", script)
        recipe_start = script.index("gtceu.assembler('odd:epoxy_board')")
        bare_board = script[recipe_start:script.index(".itemOutputs", recipe_start)]
        self.assertIn("'bloodmagic:infusedslate'", bare_board)
        self.assertIn(".itemOutputs('2x gtceu:epoxy_circuit_board')", script)
        etching_start = script.index("event.remove({ output: 'gtceu:epoxy_printed_circuit_board' })")
        etching = script[etching_start:]
        self.assertIn("'gtceu:epoxy_circuit_board'", etching)
        self.assertNotIn("bloodmagic:infusedslate", etching)
        self.assertIn(".itemOutputs('gtceu:epoxy_printed_circuit_board')", etching)

    def test_lower_tier_board_recipes_and_imbued_slate_route_remain(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "server_scripts", "blood_magic.js"), encoding="utf-8") as file:
            blood_magic = file.read()
        with open(os.path.join(root, "kubejs", "server_scripts", "phenolic_boards.js"), encoding="utf-8") as file:
            phenolic_boards = file.read()
        self.assertIn("event.remove({ output: 'gtceu:phenolic_circuit_board' })", phenolic_boards)
        self.assertIn("event.recipes.gtceu.assembler('odd:phenolic_board')", phenolic_boards)
        self.assertNotIn("event.remove({ output: 'bloodmagic:infusedslate' })", blood_magic)
        diviner = next(entry for entry in importlib.import_module("chapters.blood").QUESTS
                       if entry["key"] == "diviner")
        self.assertIn("inscription", diviner["after"])
        inscription = next(entry for entry in importlib.import_module("chapters.blood").QUESTS
                           if entry["key"] == "inscription")
        self.assertIn("third_tier", inscription["after"])
        self.assertIn("imbued slates", " ".join(diviner["text"]))

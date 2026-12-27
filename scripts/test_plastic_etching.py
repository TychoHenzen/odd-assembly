import types
import unittest

import check_pack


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

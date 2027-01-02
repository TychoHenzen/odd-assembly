import unittest
from pathlib import Path

from checks.iv import BARE, BARE_ROUTES, SLATE
from test_iv_boards import dungeon_rule, problems, stock


class IVBoardReviewFixTest(unittest.TestCase):
    def test_dungeon_requires_an_orb_with_capacity_for_80000_lp(self):
        rule = dungeon_rule()
        options = [slot.options for slot in rule.slots]
        self.assertIn(("bloodmagic:masterbloodorb",), options)
        self.assertNotIn(("bloodmagic:magicianbloodorb",), options)

    def test_runtime_board_gate_fails_when_an_expected_recipe_is_missing(self):
        script = Path("kubejs/server_scripts/blood_magic_iv.js").read_text(encoding="utf-8")
        self.assertIn("matches !== 1", script)
        self.assertIn("expected one ${recipeId}, found ${matches}", script)

    def test_runtime_board_gate_fails_when_item_inputs_are_missing(self):
        script = Path("kubejs/server_scripts/blood_magic_iv.js").read_text(encoding="utf-8")
        self.assertIn("has no item inputs", script)

    def test_malformed_sized_board_counts_are_reported(self):
        recipes = stock()
        recipes[0]["json"]["inputs"]["item"][0]["content"].pop("count")
        self.assertEqual(problems(recipes), [
            f"IV board recipe {sorted(BARE_ROUTES)[0]} has an invalid sized count for input {SLATE}"
        ])
        recipes = stock()
        recipes[0]["json"]["outputs"]["item"][0]["content"]["count"] = "one"
        self.assertEqual(problems(recipes), [
            f"IV board recipe {sorted(BARE_ROUTES)[0]} has an invalid sized count for output {BARE}"
        ])

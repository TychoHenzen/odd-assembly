import unittest
from pathlib import Path
from types import SimpleNamespace

from checks.blood_magic import ACTIONS
from checks.blood_magic_dungeon import MAGICIAN_ORB_CAPACITY, SIMPLE_DUNGEON_LP, SIMPLE_DUNGEON_LP_FACT
from checks.iv import BARE, BARE_ROUTES, SLATE
from checks.rules import Reader
from checks.solver import Solver
from checks.world import ENDLESS
from test_iv_boards import dungeon_rule, problems, stock


def lp_fill_rule():
    action = next(action for action in ACTIONS if action[0].startswith("filling a magician blood orb"))
    return Reader(SimpleNamespace()).world_rule(*action)


def each_missing_input_blocks_lp_fact(rule, starts):
    for key in starts:
        without = {item: value for item, value in starts.items() if item != key}
        if Solver([rule], without).reaches(SIMPLE_DUNGEON_LP_FACT):
            return False
    return True


def lp_fact_requires_every_input(rule):
    starts = {slot.options[0]: ENDLESS for slot in rule.slots}
    if not Solver([rule], starts).reaches(SIMPLE_DUNGEON_LP_FACT):
        return False
    return each_missing_input_blocks_lp_fact(rule, starts)


class IVBoardReviewFixTest(unittest.TestCase):
    def test_dungeon_requires_magician_orb_and_80000_lp_fact(self):
        rule = dungeon_rule()
        options = [slot.options for slot in rule.slots]
        self.assertIn(("bloodmagic:magicianbloodorb",), options)
        self.assertIn((SIMPLE_DUNGEON_LP_FACT,), options)

    def test_80000_lp_fact_requires_orb_dagger_and_tier_three_altar(self):
        self.assertGreaterEqual(MAGICIAN_ORB_CAPACITY, SIMPLE_DUNGEON_LP)
        self.assertTrue(lp_fact_requires_every_input(lp_fill_rule()))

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

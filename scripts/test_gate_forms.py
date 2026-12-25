"""E1 and E2: without every recipe of one form of crafting, a player loses a quest item, and an MV
factory takes at least 10 crafts of the form. These tests run scripts/checks/forms.py on small rule
sets. Against the real recipes, `python scripts/check_pack.py` runs the same check. test_checks.py
imports GateFormsTest, so `python scripts/test_checks.py` runs these too.
"""
import os
import sys
import unittest
from collections import Counter
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

from checks import forms  # noqa: E402
from checks.rules import Rule, Slot  # noqa: E402

TABLE = "bloodmagic:alchemytable"
KINDS = {"odd:bearing": TABLE, "odd:motor": "gtceu:assembler", "odd:by_hand": "minecraft:crafting_shaped"}
BEARING = Rule("odd:bearing", [Slot(("steel",), 1, True)], [("bearing", 4)])
MOTOR = Rule("odd:motor", [Slot(("bearing",), 1, True)], [("motor", 1)])
BY_HAND = Rule("odd:by_hand", [Slot(("steel",), 1, True)], [("motor", 1)])
GATE = forms.Gate("the test table", TABLE, "motor", ("bearing",))


class GateFormsTest(unittest.TestCase):
    def setUp(self):
        start = mock.patch.object(forms.world, "START", {"steel": 1000})
        start.start()
        self.addCleanup(start.stop)

    def checked(self, rules, tasks=("motor",), **more):
        """A Forms of these rules. more may hold the cheapest `recipe` of each item, and `demanded`, the
        demand of the MV factory."""
        demanded = more.get("demanded", ((), ()))
        with mock.patch.object(forms, "demand", return_value=tuple(map(Counter, demanded))):
            return forms.Forms(rules, KINDS, (list(tasks), ({}, more.get("recipe", {}), [])))

    def test_a_form_gates_what_only_it_makes_a_way_to(self):
        self.assertEqual(self.checked([BEARING, MOTOR], ("motor", "steel")).lost_without(TABLE), ["motor"])

    def test_a_second_route_to_the_same_item_means_no_gate(self):
        self.assertEqual(self.checked([BEARING, MOTOR, BY_HAND]).lost_without(TABLE), [])

    def test_an_item_that_a_player_never_reaches_is_not_counted_as_lost(self):
        self.assertEqual(self.checked([BEARING, MOTOR], ("nowhere",)).lost_without(TABLE), [])

    def test_a_form_that_takes_nothing_away_is_reported(self):
        lines = list(forms.gate_problems(GATE, [], 50))
        self.assertEqual(len(lines), 1)
        self.assertIn("gates nothing", lines[0])

    def test_a_form_that_a_factory_barely_uses_is_a_toll(self):
        lines = list(forms.gate_problems(GATE, ["motor"], forms.MIN_CRAFTS - 1))
        self.assertEqual(len(lines), 1)
        self.assertIn("toll", lines[0])
        self.assertEqual(list(forms.gate_problems(GATE, ["motor"], forms.MIN_CRAFTS)), [])

    def test_a_recipe_of_the_form_counts_its_crafts_and_a_flower_counts_the_parts(self):
        pack = self.checked([BEARING, MOTOR], recipe={"bearing": "odd:bearing"},
                            demanded=({"bearing": 186, "stone": 66}, {"odd:bearing": 46}))
        flower = forms.Gate("the flower", "botania:marimorphosis", "hull", ("stone", "other_stone"))
        self.assertEqual((pack.crafts_of(GATE), pack.crafts_of(flower)), (46, 66))

    def test_a_craft_of_the_same_item_by_another_form_is_not_counted(self):
        pack = self.checked([BEARING, BY_HAND], recipe={"bearing": "odd:by_hand"},
                            demanded=({"bearing": 186}, {"odd:by_hand": 99}))
        self.assertEqual(pack.crafts_of(GATE), 186)

    def test_a_form_that_gated_before_must_still_gate(self):
        with mock.patch.object(forms, "KEPT", (TABLE,)), mock.patch.object(forms, "GATES", ()):
            self.assertEqual(list(self.checked([BEARING, MOTOR]).problems()), [])
            lines = list(self.checked([BEARING, MOTOR, BY_HAND]).problems())
        self.assertEqual(len(lines), 1)
        self.assertIn(TABLE, lines[0])

    def test_the_five_forms_are_named_by_their_recipe_types_and_eight_stones(self):
        self.assertEqual([gate.kind for gate in forms.GATES], [
            "bloodmagic:alchemytable", "bloodmagic:array", "bloodmagic:arc", "botania:brew", "botania:marimorphosis"])
        self.assertEqual(len(forms.STONES), 8)
        for kind in ("bloodmagic:altar", "botania:mana_infusion", "botania:runic_altar", "create:sequenced_assembly"):
            self.assertIn(kind, forms.KEPT)

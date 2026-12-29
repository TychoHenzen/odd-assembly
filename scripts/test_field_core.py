"""Tests for the field core (#25): the generators that take it, its field, its catalyst and its quests.

test_checks.py imports FieldCoreTest, so `python scripts/test_checks.py` runs these too.
"""
import importlib
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

import gen_fields  # noqa: E402
from checks.adapter import Context  # noqa: E402
from checks.field_core import field_core_problems  # noqa: E402
from checks.recipes import ADAPTERS  # noqa: E402
from checks.rules import Reader, Rule, Slot, need  # noqa: E402


class FieldCoreTest(unittest.TestCase):
    def quest(self, key):
        return {entry["key"]: entry for entry in importlib.import_module("chapters.hv").QUESTS}[key]

    def needs(self, key):
        return [task["item"] for task in self.quest(key)["tasks"] if task["type"] == "item"]

    def generator_rule(self, name, tier, *extra):
        return Rule(name, [need("gtceu:quantum_eye"), *extra], [(f"gtceu:{tier}_field_generator", 1)])

    def test_every_recipe_of_an_hv_or_higher_field_generator_takes_a_field_core(self):
        core = Slot(("odd:field_core",), 1, True)
        rules = [self.generator_rule(f"gtceu:{kind}/field_generator_{tier}", tier, core)
                 for tier in ("hv", "ev", "uv") for kind in ("assembler", "assembly_line")]
        self.assertEqual(field_core_problems(rules), [])
        bare = self.generator_rule("gtceu:assembler/field_generator_ev", "ev")
        self.assertEqual(field_core_problems(rules + [bare]), [
            "gtceu:assembler/field_generator_ev makes gtceu:ev_field_generator without using up an odd:field_core"])

    def test_a_field_core_that_is_only_held_does_not_count_and_the_hv_generator_must_exist(self):
        held = need("odd:field_core")
        self.assertEqual(len(field_core_problems([self.generator_rule("a:held", "hv", held)])), 1)
        # The LV and MV generators keep GregTech's recipes, and nothing else makes the HV one.
        problems = field_core_problems([self.generator_rule("a:lv", "lv"), self.generator_rule("a:mv", "mv")])
        self.assertEqual(problems, ["no recipe makes gtceu:hv_field_generator"])

    def test_a_recycling_rule_for_a_generator_needs_no_core(self):
        core = Slot(("odd:field_core",), 1, True)
        taken_apart = Rule("a:recycle", [need("gtceu:hv_field_generator")], [("gtceu:hv_field_generator", 1)], True)
        rules = [self.generator_rule("a:hv", "hv", core), taken_apart]
        self.assertEqual(field_core_problems(rules), [])

    def test_the_script_edits_every_recipe_for_a_generator_from_hv_up(self):
        path = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts", "field_generators.js")
        with open(path, newline="") as file:
            script = file.read()
        for tier in ("hv", "ev", "iv", "luv", "zpm", "uv"):
            self.assertIn(f"'{tier}'", script)
        for tier in ("lv", "mv"):
            self.assertNotIn(f"'{tier}'", script)
        self.assertIn("odd:field_core", script)
        for kind in ("assembler", "assembly_line"):
            self.assertIn(f"'{kind}'", script)

    def test_combination_crafting_needs_a_core_pedestals_and_power_from_gregtech(self):
        recipe = {"type": "extendedcrafting:combination", "input": {"item": "a:manasteel"},
                  "ingredients": [{"item": "a:pearl"}, {"item": "a:slate"}], "result": {"item": "odd:field_catalyst"},
                  "powerCost": 51200, "powerRate": 512}
        exports = types.SimpleNamespace(items=set(), fluids=set(), block_items={}, item_tags={}, fluid_tags={},
                                        block_tags={})
        context = Context(Reader(exports), {}, ADAPTERS)
        (slots, made), = ADAPTERS[recipe["type"]](recipe, context)
        kept = {slot.options[0] for slot in slots if not slot.consumed}
        used = {slot.options[0] for slot in slots if slot.consumed}
        self.assertEqual(kept, {"extendedcrafting:crafting_core", "extendedcrafting:pedestal",
                                "@power:2"})
        self.assertEqual(used, {"a:manasteel", "a:pearl", "a:slate"})
        self.assertEqual(made, [("odd:field_catalyst", 1)])

    def test_the_field_core_comes_from_a_manasteel_casing_and_a_catalyst(self):
        field = gen_fields.FIELDS["field_core"]
        self.assertEqual(field["output"], ("odd:field_core", 4))
        self.assertEqual(field["catalyst"], "odd:field_catalyst")
        self.assertEqual(field["blocks"]["M"], "botania:manasteel_block")
        marks = "".join(row for layer in field["layers"] for row in layer)
        self.assertGreater(marks.count("M"), marks.count("H"))
        self.assertEqual({mark for mark in marks} - {"-"}, set(field["blocks"]))

    def test_the_quest_for_the_cores_names_the_turtle_program_and_the_hoppers(self):
        quest = self.quest("field_core")
        self.assertEqual(self.needs("field_core"), ["odd:field_core"])
        tasks = [task for task in quest["tasks"] if task["type"] == "item"]
        self.assertEqual(tasks[0]["count"], 4)
        self.assertIn("field field_core", " ".join(quest["text"]))
        self.assertIn("hoppers", " ".join(quest["text"]))
        self.assertIn("pedestal", " ".join(quest["text"]))
        self.assertIn("field_catalyst", self.quest("field_core")["after"])
        self.assertIn("field_core", self.quest("hv_field_generator")["after"])

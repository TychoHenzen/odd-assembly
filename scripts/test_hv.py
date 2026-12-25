"""Tests for the High Voltage chapter, the quests it adds to other chapters, and its shop.

test_checks.py imports HighVoltageTest, so `python scripts/test_checks.py` runs these too.
"""
import importlib
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

import gen_fields  # noqa: E402
import geometry  # noqa: E402
import layout  # noqa: E402
import shop  # noqa: E402
from checks.adapter import Context  # noqa: E402
from checks.field_core import field_core_problems  # noqa: E402
from checks.recipes import ADAPTERS  # noqa: E402
from checks.rules import Reader, Rule, Slot, need  # noqa: E402
from prices import Prices  # noqa: E402

COIN_CHAIN = [("odd:bronze_coin", 1), ("odd:steel_coin", 10), ("odd:aluminium_coin", 100),
              ("odd:stainless_steel_coin", 1000)]
# The coin takes the press that prints it, and the 16k component takes the HV assembler.
WANTED_DEPENDENCIES = {("hv", "hv_hull"): "stainless", ("hv", "hv_polarizer"): "hv_hull",
                       ("hv", "hv_press"): "hv_hull", ("hv", "hv_assembler"): "hv_hull",
                       ("hv", "stainless_coin"): "hv_press", ("hv", "hv_motor"): "stainless",
                       ("ae2", "cell_16k"): "hv/hv_assembler", ("ae2", "ex_provider"): "autocraft"}


class HighVoltageTest(unittest.TestCase):
    def setUp(self):
        self.modules = {key: importlib.import_module(f"chapters.{key}") for key in ("mv", "ae2", "hv")}
        self.addCleanup(setattr, shop, "SHOP", shop.SHOP)

    def quest(self, chapter, key):
        return {entry["key"]: entry for entry in self.modules[chapter].QUESTS}[key]

    def needs(self, chapter, key):
        return [task["item"] for task in self.quest(chapter, key)["tasks"] if task["type"] == "item"]

    def test_the_book_goes_on_after_milestone_1(self):
        milestone = self.quest("mv", "milestone")
        self.assertNotIn("end of the first release", " ".join(milestone["text"]))
        first = self.modules["hv"].QUESTS[0]
        self.assertEqual(self.needs("hv", first["key"]), ["gtceu:hv_machine_hull"])
        self.assertIn("mv/milestone", first["after"])
        self.assertEqual(self.modules["hv"].GROUP, "milestone2")
        book = importlib.import_module("chapters")
        self.assertIn(("milestone2", "The Main Line: High Voltage"), book.GROUPS)
        self.assertIn("hv", book.CHAPTERS)

    def test_the_chapter_covers_what_hv_changes(self):
        self.assertEqual(self.needs("hv", "stainless"), ["gtceu:stainless_steel_ingot"])
        self.assertEqual(self.needs("hv", "hv_polarizer"), ["gtceu:hv_polarizer"])
        self.assertEqual(self.needs("hv", "stainless_coin"), ["odd:stainless_steel_coin"])
        self.assertEqual(self.needs("ae2", "cell_16k"), ["ae2:item_storage_cell_16k"])
        self.assertEqual(self.needs("ae2", "ex_provider"), ["expatternprovider:ex_pattern_provider"])
        for entry in self.modules["hv"].QUESTS + [self.quest("ae2", "cell_16k"), self.quest("ae2", "ex_provider")]:
            self.assertTrue(entry["text"], entry["key"])

    def test_a_dependency_leads_from_the_quest_whose_item_is_needed(self):
        # The hull takes stainless plates, and the machines below take a hull.
        for (chapter, key), before in WANTED_DEPENDENCIES.items():
            self.assertIn(before, self.quest(chapter, key)["after"], f"{chapter}/{key}")
        known = {entry["key"] for entry in self.modules["hv"].QUESTS} | {
            "mv/milestone", "odd2/magnet_supply", "botania/infusion", "blood/apprentice_orb",
            "mv/mv_circuit_assembler", "mv/polyethylene"}
        for entry in self.modules["hv"].QUESTS:
            self.assertLessEqual(set(entry["after"]), known, entry["key"])

    def stall(self):
        """Builds the High Voltage shop with every item priced at 900, and returns it with what it sells."""
        shop.SHOP = [row for row in shop.SHOP if row[0] == "hv"]
        sold = [entry[0] for rows in shop.SHOP[0][3].values() for entry in rows]
        cost = dict(COIN_CHAIN) | dict.fromkeys(sold, 900)
        stalls, problems = shop.build(self.modules, Prices(cost, COIN_CHAIN))
        self.assertEqual(problems, [])
        return stalls["shop_hv"], sold

    def test_the_shop_sells_for_stainless_coins_after_the_first_quest_with_the_item(self):
        stall, sold = self.stall()
        buys = [entry for entry in stall.QUESTS if entry["key"].startswith("buy_")]
        self.assertEqual(len(buys), len(sold))
        for entry in buys:
            self.assertEqual(entry["tasks"][0]["item"], "odd:stainless_steel_coin", entry["key"])
            self.assertEqual(len(entry["after"]), 1, entry["key"])

    def test_the_new_chapters_have_no_overlap(self):
        stall, _ = self.stall()
        for key, chapter in (("hv", self.modules["hv"]), ("shop_hv", stall)):
            self.assertEqual(list(layout.overlap_problems(key, chapter.QUESTS)), [], key)

    def test_a_line_that_grazes_an_icon_runs_under_it(self):
        # The first layout of this chapter drew the line from stainless steel to the coin 0.06 above the motor's
        # square, and the rendered frame showed it touching the circle.
        start, end, motor = ({"x": x, "y": y, "size": 1} for x, y in ((0, 0), (8, 0.75), (2, 0.75)))
        self.assertTrue(geometry.passes_under(start, end, motor))
        self.assertFalse(geometry.passes_under(start, end, dict(motor, y=1.2)))

    # The field core (#25). E1 to E4 of the issue.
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
        quest = self.quest("hv", "field_core")
        self.assertEqual(self.needs("hv", "field_core"), ["odd:field_core"])
        tasks = [task for task in quest["tasks"] if task["type"] == "item"]
        self.assertEqual(tasks[0]["count"], 4)
        self.assertIn("field field_core", " ".join(quest["text"]))
        self.assertIn("hoppers", " ".join(quest["text"]))
        self.assertIn("pedestal", " ".join(quest["text"]))
        self.assertIn("field_catalyst", self.quest("hv", "field_core")["after"])
        self.assertIn("field_core", self.quest("hv", "hv_field_generator")["after"])

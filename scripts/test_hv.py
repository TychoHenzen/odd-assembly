"""Tests for the High Voltage chapter, the quests it adds to other chapters, and its shop.

test_checks.py imports HighVoltageTest, so `python scripts/test_checks.py` runs these too.
"""
import importlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

import geometry  # noqa: E402
import layout  # noqa: E402
import shop  # noqa: E402
from prices import Prices  # noqa: E402

COIN_CHAIN = [("odd:bronze_coin", 1), ("odd:steel_coin", 10), ("odd:aluminium_coin", 100),
              ("odd:stainless_steel_coin", 1000)]
# The coin takes the press that prints it, and the 16k component takes the HV assembler.
WANTED_DEPENDENCIES = {("hv", "hv_hull"): "stainless", ("hv", "hv_polarizer"): "hv_hull",
                       ("hv", "hv_press"): "hv_hull", ("hv", "hv_assembler"): "hv_hull",
                       ("hv", "stainless_coin"): "hv_press", ("hv", "hv_motor"): "stainless",
                       ("hv", "ore_factory"): "hv_hull",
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
            "mv/milestone", "odd2/magnet_supply", "sifting/compressed_rest", "steam/blaze_burner",
            "botania/infusion", "blood/apprentice_orb", "odd2/runes", "mv/mv_circuit_assembler",
            "mv/polyethylene"}
        for entry in self.modules["hv"].QUESTS:
            self.assertLessEqual(set(entry["after"]), known, entry["key"])

    def test_hv_quests_teach_emitters_boards_and_gold_cable_automation(self):
        emitter = self.quest("hv", "hv_emitter")
        board = self.quest("hv", "plastic_board")
        cable = self.quest("hv", "gold_cable")
        self.assertEqual(self.needs("hv", "hv_emitter"), ["gtceu:hv_emitter"])
        self.assertEqual(self.needs("hv", "plastic_board"), ["gtceu:plastic_circuit_board"])
        self.assertEqual(self.needs("hv", "gold_cable"), ["gtceu:gold_single_cable"])
        self.assertIn("runic altar", " ".join(emitter["text"]))
        self.assertIn("pipes", " ".join(emitter["text"]))
        self.assertIn("chemical reactor", " ".join(board["text"]))
        self.assertIn("dip gold", " ".join(cable["text"]))
        self.assertIn("spout", " ".join(cable["text"]))
        self.assertIn("odd2/runes", emitter["after"])

    def test_gold_cable_uses_only_the_polyethylene_pool(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "server_scripts", "lychee.js"), encoding="utf-8") as source:
            lychee = source.read()
        with open(os.path.join(root, "kubejs", "data", "computercraft", "lua", "rom", "programs",
                               "turtle", "dip.lua"), encoding="utf-8") as source:
            turtle = source.read()
        self.assertIn("event.remove({ output: 'gtceu:gold_single_cable' })", lychee)
        self.assertIn("dip('dip_gold_cable'", lychee)
        self.assertIn('pool = "odd:polyethylene"', turtle)
        self.assertIn('input = "gtceu:gold_single_wire"', turtle)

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

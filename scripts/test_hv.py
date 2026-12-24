"""Tests for the High Voltage chapter, the quests it adds to other chapters, and its shop.

test_checks.py imports HighVoltageTest, so `python scripts/test_checks.py` runs these too.
"""
import importlib
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

import geometry  # noqa: E402
import layout  # noqa: E402
import shop  # noqa: E402
from prices import Prices  # noqa: E402

CREATE_JS = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts", "create.js")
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
            "mv/milestone", "odd2/magnet_supply", "sifting/compressed_rest", "steam/blaze_burner"}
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

    @property
    def script(self):
        """The text of create.js, which gives HV its mechanism, tempered rivets and casing."""
        with open(CREATE_JS, encoding="utf-8") as handle:
            return handle.read()

    def hv_casing(self):
        found = re.search(r"casing\('hv', (\d+), \[([^\]]*)\], \{(.*?)\n  \}\)", self.script, re.DOTALL)
        self.assertIsNotNone(found, "create.js has no HV casing")
        return int(found.group(1)), re.findall(r"'([^']*)'", found.group(2)), found.group(3)

    def test_the_hv_mechanism_goes_round_the_line_three_times_and_the_arm_and_conveyor_take_it(self):
        self.assertIn("mechanism('hv', 'stainless_steel', 'steel', 'gold', 3)", self.script)
        self.assertIn("movingParts('hv', 'stainless_steel', 'gold')", self.script)
        # The helper that builds the arm and the conveyor reads the part from the tier, so HV takes odd:hv_mechanism.
        self.assertIn("const part = `odd:${tier}_mechanism`", self.script)

    def test_the_lv_and_mv_mechanisms_and_casings_keep_their_recipes(self):
        self.assertIn("mechanism('lv', 'steel', 'steel', 'tin', 1)", self.script)
        self.assertIn("mechanism('mv', 'aluminium', 'aluminium', 'copper', 2)", self.script)
        self.assertIn("casing('lv', 2, ['PPPPP', 'PR RP', 'P C P', 'PR RP', 'PPPPP']", self.script)
        self.assertIn("casing('mv', 3, ['PPPPPP', 'PPRRPP', 'PRCCRP', 'PRCCRP', 'PPRRPP', 'PPPPPP']", self.script)

    def test_the_rivets_need_a_superheated_basin(self):
        found = re.search(r"event\.custom\(\{(?:(?!event\.custom).)*?\}\)\.id\('odd:create/tempered_rivets'\)",
                          self.script, re.DOTALL)
        self.assertIsNotNone(found, "create.js has no recipe for the tempered rivets")
        recipe = found.group(0)
        self.assertIn("type: 'create:mixing'", recipe)
        self.assertIn("heatRequirement: 'superheated'", recipe)
        self.assertIn("forge:bolts/stainless_steel", recipe)
        self.assertIn("minecraft:blaze_powder", recipe)
        self.assertIn("item: 'odd:tempered_rivets'", recipe)

    def test_the_hv_casing_is_a_seven_by_seven_grid_that_gives_four_casings_for_eight_plates_each(self):
        count, rows, key = self.hv_casing()
        self.assertEqual(count, 4)
        self.assertEqual([len(row) for row in rows], [7] * 7)
        cells = "".join(rows)
        self.assertEqual(cells.count("P"), 8 * count)
        self.assertGreaterEqual(cells.count("R"), 1)
        self.assertEqual(set(cells) - {" "}, {"P", "R"})
        self.assertIn("odd:tempered_rivets", key)
        self.assertIn("forge:plates/stainless_steel", key)

    def test_no_gregtech_recipe_for_the_hv_casing_is_left(self):
        # casing() removes both of GregTech's recipes for the tier it is given.
        self.assertIn("event.remove({ id: `gtceu:shaped/casing_${tier}` })", self.script)
        self.assertIn("event.remove({ id: `gtceu:assembler/casing_${tier}` })", self.script)

    def test_nothing_turns_rotation_into_electricity(self):
        self.assertIn("event.remove({ id: 'createaddition:mechanical_crafting/alternator' })", self.script)

    @property
    def quests(self):
        return {entry["key"]: entry for entry in self.modules["hv"].QUESTS}

    def test_the_chapter_asks_for_the_mechanism_the_rivets_and_the_casing(self):
        self.assertEqual(self.needs("hv", "hv_mechanism"), ["odd:hv_mechanism"])
        self.assertEqual(self.needs("hv", "tempered_rivets"), ["odd:tempered_rivets"])
        self.assertEqual(self.needs("hv", "hv_casing"), ["gtceu:hv_machine_casing"])

    def test_each_quest_says_how_to_feed_its_line(self):
        text = {key: " ".join(self.quests[key]["text"]) for key in ("hv_mechanism", "tempered_rivets", "hv_casing")}
        self.assertIn("pattern provider", text["hv_mechanism"])
        self.assertIn("deployer", text["hv_mechanism"])
        self.assertIn("blaze cake", text["tempered_rivets"])
        self.assertIn("belt", text["hv_casing"])
        self.assertIn("crafter array", text["hv_casing"])

    def test_a_quest_comes_after_the_quests_whose_items_it_needs(self):
        self.assertIn("tempered_rivets", self.quests["hv_casing"]["after"])
        self.assertIn("hv_casing", self.quests["hv_hull"]["after"])
        self.assertIn("hv_mechanism", self.quests["hv_assembler"]["after"])
        self.assertIn("steam/blaze_burner", self.quests["tempered_rivets"]["after"])

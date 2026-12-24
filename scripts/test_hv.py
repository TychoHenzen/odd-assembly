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

COIN_CHAIN = [("odd:bronze_coin", 1), ("odd:steel_coin", 10), ("odd:aluminium_coin", 100),
              ("odd:stainless_steel_coin", 1000)]
# The coin takes the press that prints it, and the 16k component takes the HV assembler.
WANTED_DEPENDENCIES = {("hv", "hv_hull"): "stainless", ("hv", "hv_polarizer"): "hv_hull",
                       ("hv", "hv_press"): "hv_hull", ("hv", "hv_assembler"): "hv_hull",
                       ("hv", "stainless_coin"): "hv_press", ("hv", "hv_motor"): "stainless",
                       ("hv", "ore_factory"): "hv_hull",
                       ("ae2", "cell_16k"): "hv/hv_assembler", ("ae2", "ex_provider"): "autocraft"}


def script(kind, name):
    """The text of a KubeJS script, where kind is server_scripts or startup_scripts."""
    path = os.path.join(os.path.dirname(HERE), "kubejs", kind, name)
    with open(path, encoding="utf-8", newline="") as file:
        return file.read()


def ore_factory_rows():
    """Maps the stone of each ore factory row to the ores it gives, read from server_scripts/ore_factory.js."""
    rows = re.findall(r"stone: '([^']+)',\s*ores: \[([^\]]*)\]", script("server_scripts", "ore_factory.js"))
    return {stone: [re.sub(r"^\d+x ", "", ore) for ore in re.findall(r"'([^']+)'", ores)] for stone, ores in rows}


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
            "mv/milestone", "odd2/magnet_supply", "sifting/compressed_rest"}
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

    def test_the_ore_factory_turns_granite_into_raw_ilmenite(self):
        # E1: the first output of the granite row is ilmenite, the GregTech ore of titanium.
        self.assertEqual(ore_factory_rows()["odd:compressed_crushed_granite"][0], "gtceu:raw_ilmenite")

    def test_the_ore_factory_turns_end_stone_into_both_tungsten_ores(self):
        # E2: scheelite and tungstate, and only end stone gives them.
        rows = ore_factory_rows()
        self.assertEqual(rows["odd:compressed_crushed_end_stone"][:2], ["gtceu:raw_scheelite", "gtceu:raw_tungstate"])
        for stone, ores in rows.items():
            if stone != "odd:compressed_crushed_end_stone":
                self.assertNotIn("gtceu:raw_scheelite", ores, stone)

    def test_the_ore_factory_turns_diorite_into_certus_quartz(self):
        # E3: the certus quartz is GregTech's raw certus quartz, and it is the first output.
        self.assertEqual(ore_factory_rows()["odd:compressed_crushed_diorite"][0], "gtceu:raw_certus_quartz")
        self.assertEqual(len(ore_factory_rows()), 3)

    def test_the_ore_factory_is_a_multiblock_that_needs_an_hv_hatch(self):
        # A formed ore factory on HV power: the recipes run at 480 EU per tick, which only an HV hatch
        # delivers, and the multiblock takes the energy, item input and item output hatches.
        recipes = script("server_scripts", "ore_factory.js")
        self.assertIn("event.recipes.gtceu.ore_factory(", recipes)
        self.assertIn("const ORE_FACTORY_EU_PER_TICK = 480", recipes)
        self.assertIn("gtceu:hv_machine_hull", recipes)
        machine = script("startup_scripts", "ore_factory.js")
        self.assertIn("event.create('ore_factory', 'multiblock')", machine)
        self.assertIn(".recipeType('ore_factory')", machine)
        for ability in ("IMPORT_ITEMS", "EXPORT_ITEMS", "INPUT_ENERGY"):
            self.assertIn(f"PartAbility.{ability}", machine)

    def test_the_ore_factory_takes_only_the_compressed_blocks_that_exist(self):
        # The input of each row is one of the compressed blocks of startup_scripts/compressed_blocks.js, so the
        # ore factory adds no compressed block.
        blocks = script("startup_scripts", "compressed_blocks.js")
        for stone in ore_factory_rows():
            self.assertIn(f"compressed('{stone.removeprefix('odd:compressed_')}'", blocks, stone)

    def test_the_hv_chapter_has_a_quest_for_the_ore_factory(self):
        # E4: the quest asks for raw ilmenite and raw scheelite and says how to build and feed the factory.
        quest = self.quest("hv", "ore_factory")
        self.assertEqual(self.needs("hv", "ore_factory"), ["gtceu:raw_ilmenite", "gtceu:raw_scheelite"])
        text = " ".join(quest["text"])
        for words in ("3 by 3 by 3", "casing", "HV energy hatch", "granite", "end stone", "diorite", "certus quartz",
                      "pattern provider", "conveyor"):
            self.assertIn(words, text)

    def test_sieves_the_sifter_and_the_orechid_keep_their_drops(self):
        # Keeps: the ore factory adds no sieve drop and removes no recipe. The only sieve rows that name an
        # ore of the factory are the ones that already gave certus quartz.
        factory = script("server_scripts", "ore_factory.js")
        self.assertNotIn("event.remove", factory)
        sieving = script("server_scripts", "sifting.js")
        for ore in ("raw_ilmenite", "raw_scheelite", "raw_tungstate"):
            self.assertNotIn(ore, sieving)
        self.assertEqual(sieving.count("gtceu:raw_certus_quartz"), 1)
        self.assertNotIn("ore_factory", script("server_scripts", "botania.js"))

"""Tests for the ore factory: its recipes, its multiblock and its quest in the HV chapter.

test_checks.py imports OreFactoryTest, so `python scripts/test_checks.py` runs these too.
"""
import importlib
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]


def script(kind, name):
    """The text of a KubeJS script, where kind is server_scripts or startup_scripts."""
    path = os.path.join(os.path.dirname(HERE), "kubejs", kind, name)
    with open(path, encoding="utf-8", newline="") as file:
        return file.read()


def ore_factory_rows():
    """Maps the stone of each ore factory row to the ores it gives, read from server_scripts/ore_factory.js."""
    rows = re.findall(r"stone: '([^']+)',\s*ores: \[([^\]]*)\]", script("server_scripts", "ore_factory.js"))
    return {stone: [re.sub(r"^\d+x ", "", ore) for ore in re.findall(r"'([^']+)'", ores)] for stone, ores in rows}


class OreFactoryTest(unittest.TestCase):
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
        quest = {entry["key"]: entry for entry in importlib.import_module("chapters.hv").QUESTS}["ore_factory"]
        wanted = [task["item"] for task in quest["tasks"] if task["type"] == "item"]
        self.assertEqual(wanted, ["gtceu:raw_ilmenite", "gtceu:raw_scheelite"])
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

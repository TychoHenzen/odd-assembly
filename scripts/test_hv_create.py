"""Tests for the HV parts that Create makes: the mechanism, the tempered rivets and the casing.

They read the recipes from kubejs/server_scripts/create.js and the quests from the HV chapter.
test_checks.py imports HvCreatePartsTest, so `python scripts/test_checks.py` runs these too.
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

from chapters import hv  # noqa: E402

CREATE_JS = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts", "create.js")


class HvCreatePartsTest(unittest.TestCase):
    @property
    def script(self):
        """The text of create.js, which gives HV its mechanism, tempered rivets and casing."""
        with open(CREATE_JS, encoding="utf-8") as handle:
            return handle.read()

    def casing(self, tier):
        """The count, the rows of the grid and the key of the casing recipe of a tier."""
        found = re.search(rf"casing\('{tier}', (\d+), \[([^\]]*)\],\s*\{{(.*?)\n  \}}\)", self.script, re.DOTALL)
        if found is None:
            self.fail(f"create.js has no {tier.upper()} casing")
        return int(found.group(1)), re.findall(r"'([^']*)'", found.group(2)), found.group(3)

    @property
    def quests(self):
        return {entry["key"]: entry for entry in hv.QUESTS}

    def needs(self, key):
        return [task["item"] for task in self.quests[key]["tasks"] if task["type"] == "item"]

    def test_the_hv_mechanism_goes_round_the_line_three_times_and_the_arm_and_conveyor_take_it(self):
        self.assertIn("mechanism('hv', 'stainless_steel', 'steel', 'gold', 3)", self.script)
        self.assertIn("movingParts('hv', 'stainless_steel', 'gold')", self.script)
        # The helper that builds the arm and the conveyor reads the part from the tier, so HV takes odd:hv_mechanism.
        self.assertIn("const part = `odd:${tier}_mechanism`", self.script)

    def test_the_lv_and_mv_mechanisms_stay_and_the_casings_take_their_quenched_plate(self):
        self.assertIn("mechanism('lv', 'steel', 'steel', 'tin', 1)", self.script)
        self.assertIn("mechanism('mv', 'aluminium', 'aluminium', 'copper', 2)", self.script)
        lv = self.casing("lv")
        mv = self.casing("mv")
        self.assertEqual(lv[:2], (2, ["SPPPP", "PR RP", "P C P", "PR RP", "PPPPP"]))
        self.assertEqual(mv[:2], (3, ["SPPPPP", "PPRRPP", "PFCCFP", "PFCCFP", "PPRRPP", "PPPPPP"]))
        self.assertIn("S: casingPlate('lv', 'steel')", lv[2])
        self.assertIn("S: casingPlate('mv', 'aluminium')", mv[2])

    def test_the_rivets_need_a_superheated_basin(self):
        found = re.search(r"event\.custom\(\{(?:(?!event\.custom).)*?\}\)\.id\('odd:create/tempered_rivets'\)",
                          self.script, re.DOTALL)
        if found is None:
            self.fail("create.js has no recipe for the tempered rivets")
        recipe = found.group(0)
        self.assertIn("type: 'create:mixing'", recipe)
        self.assertIn("heatRequirement: 'superheated'", recipe)
        self.assertIn("forge:bolts/stainless_steel", recipe)
        self.assertIn("minecraft:blaze_powder", recipe)
        self.assertIn("item: 'odd:tempered_rivets'", recipe)

    def test_the_hv_casing_is_a_seven_by_seven_grid_that_gives_four_casings_for_eight_plates_each(self):
        count, rows, key = self.casing("hv")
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

    def test_the_chapter_asks_for_the_mechanism_the_rivets_and_the_casing(self):
        self.assertEqual(self.needs("hv_mechanism"), ["odd:hv_mechanism"])
        self.assertEqual(self.needs("tempered_rivets"), ["odd:tempered_rivets"])
        self.assertEqual(self.needs("hv_casing"), ["gtceu:hv_machine_casing"])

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

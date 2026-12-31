# ruff: noqa: F401,F811
from test_checks_shared import coil, re, server_scripts, unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart4(ReferenceTestFixture, unittest.TestCase):
    def test_the_tesla_coil_needs_a_magnetic_steel_rod_from_a_storm(self):
        scripts = server_scripts()
        # E1: the mod's own grid, with the andesite alloy in the middle swapped for the rod.
        coil = re.search(
            r"event\.remove\(\{ id: 'createaddition:mechanical_crafting/tesla_coil' \}\)(.*?)"
            r"\.id\('createaddition:mechanical_crafting/tesla_coil'\)",
            scripts["create.js"],
            re.S,
        )
        self.assertIsNotNone(coil, "the Tesla coil recipe moved")
        text = coil.group(1)
        self.assertIn("pattern: ['SSS', ' A ', 'CBC', 'PEP']", text)
        for key, ingredient in (
            ("A", "item: 'gtceu:magnetic_steel_rod'"),
            ("C", "item: 'createaddition:capacitor'"),
            ("P", "tag: 'forge:plates/brass'"),
            ("B", "item: 'create:brass_casing'"),
            ("S", "item: 'createaddition:copper_spool'"),
            ("E", "item: 'create:electron_tube'"),
        ):
            self.assertIn(f"{key}: {{ {ingredient} }}", text)
        self.assertNotIn("andesite_alloy", text)
        self.assertIn("result: { item: 'createaddition:tesla_coil' }", text)
        self.check_coil_quest()
        self.check_magnetizing_recipes(scripts["lychee.js"])

    def check_coil_quest(self):
        # E3: the coil quest waits for the storm quest, and says why.
        from chapters import odd2

        quests = {entry["key"]: entry for entry in odd2.QUESTS}
        self.assertIn("storm_steel", quests["tesla_steel"]["after"])
        words = " ".join(quests["tesla_steel"]["text"])
        self.assertIn("magnetic steel rod", words)
        self.assertIn("storm", words)
        # Keeps: the supply quest still takes either route, and the coil still magnetizes for 8000 FE.
        self.assertEqual(set(quests["magnet_supply"]["after"]), {"storm_steel", "tesla_steel"})
        self.assertTrue(quests["magnet_supply"]["any_of"])

    def check_magnetizing_recipes(self, lychee_script):
        self.assertRegex(
            lychee_script,
            r"input: \{ item: 'gtceu:steel_rod', count: 1 \},\s*"
            r"result: \{ item: 'gtceu:magnetic_steel_rod', count: 1 \},\s*energy: 8000,",
        )
        self.assertIn("max_repeats: { min: 16, max: 16 }", lychee_script)
        self.assertIn("strike('charged_certus'", lychee_script)
        self.assertIn("strike('magnetic_steel_rod'", lychee_script)

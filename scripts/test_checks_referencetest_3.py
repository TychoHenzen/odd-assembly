# ruff: noqa: F401,F811
from test_checks_shared import re, server_scripts, unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart3(ReferenceTestFixture, unittest.TestCase):
    def test_diodes_come_from_junctions_and_from_wafers(self):
        scripts = server_scripts()
        script = scripts["electronics.js"]
        removed = re.search(r"\[((?:\s*'diode_[a-z_]+',?)+)\s*\]\s*\.forEach\(name => event\.remove", script)
        self.assertIsNotNone(removed, "the list of removed diode recipes moved")
        # E1: the two stock wafer recipes stay, so they need no junction and no gallium arsenide.
        self.assertEqual(
            re.findall(r"'(diode_[a-z_]+)'", removed.group(1)),
            ["diode_glass", "diode_glass_annealed", "diode_polyethylene", "diode_polyethylene_annealed"],
        )
        # E2: a pile makes four junctions for 4000 mana, and the pool is the only place that names the dust.
        pool = re.search(r"type: 'botania:mana_infusion',(.*?)\}\)\.id\('odd:botania/doped_junction'\)", script, re.S)
        self.assertIsNotNone(pool, "the mana pool recipe moved")
        self.assertIn("input: { tag: 'forge:small_dusts/gallium_arsenide' }", pool.group(1))
        self.assertIn("output: { item: 'odd:doped_junction', count: 4 }", pool.group(1))
        self.assertRegex(pool.group(1), r"mana: 4000\s*$")
        self.assertEqual([name for name, text in scripts.items() if "gallium_arsenide" in text], ["electronics.js"])
        self.assertEqual(script.count("gallium_arsenide"), 1)
        # Keeps: each junction recipe still takes one junction, with its own wire and fluid.
        self.assertIn("'odd:doped_junction'", script.split("const diode =")[1])
        for call in (
            "diode('diode_glass', 'copper', 'glass', 1)",
            "diode('diode_glass_annealed', 'annealed_copper', 'glass', 2)",
            "diode('diode_polyethylene', 'copper', 'polyethylene', 2)",
            "diode('diode_polyethylene_annealed', 'annealed_copper', 'polyethylene', 4)",
        ):
            self.assertIn(call, script)
        # Keeps: the pocket anchor still takes doped junctions.
        self.assertIn("odd:doped_junction", scripts["extended_crafting.js"])

    def test_the_quests_name_both_diode_routes(self):
        from chapters import electronics, lv, mv

        text = {entry["key"]: " ".join(entry["text"]) for module in (electronics, lv, mv) for entry in module.QUESTS}
        for key, words in (
            ("junction", "4000 mana"),
            ("junction", "four junctions"),
            ("diodes", "silicon wafer"),
            ("junction", "without any mana"),
        ):
            self.assertIn(words, text[key])
        for key, words in text.items():
            self.assertNotIn("every one of them now has a little mana", words, key)

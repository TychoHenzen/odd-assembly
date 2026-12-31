# ruff: noqa: F401,F811
from test_checks_shared import HERE, gate, importlib, json, os, unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart4(GateTestFixture, unittest.TestCase):
    def test_the_pack_has_the_chisel_mods_and_a_picture_of_the_insulator(self):
        root = os.path.dirname(HERE)
        for name in ("rechiseled", "rechiseled-create", "supermartijn642s-core-lib"):
            self.assertTrue(os.path.isfile(os.path.join(root, "mods", name + ".pw.toml")), name)
        assets = os.path.join(root, "kubejs", "assets", "odd")
        with open(os.path.join(assets, "models", "block", "stone_insulator.json"), encoding="utf-8") as file:
            model = json.load(file)
        self.assertEqual(model["textures"]["insulator"], "odd:block/stone_insulator")
        self.assertGreaterEqual(len(model["elements"]), 4)
        # Minecraft refuses a model whose display transform has a number for a scale.
        for place, transform in model["display"].items():
            for field in ("rotation", "scale", "translation"):
                self.assertIn(len(transform.get(field, [0, 0, 0])), (3,), place)
        self.assertTrue(os.path.isfile(os.path.join(assets, "textures", "block", "stone_insulator.png")))
        with open(os.path.join(root, "kubejs", "startup_scripts", "blocks.js"), encoding="utf-8") as file:
            self.assertIn(".model('odd:block/stone_insulator')", file.read())

    def test_the_quest_book_teaches_the_chisel_and_gates_the_lv_hull(self):
        lv = importlib.import_module("chapters.lv")
        quests = {q["key"]: q for q in lv.QUESTS}
        gate = quests["insulator"]
        self.assertEqual(gate["shape"], "gear")
        self.assertEqual(gate["after"], ["steam/lv_casing"])
        self.assertIn("odd:stone_insulator", json.dumps(gate["tasks"]))
        # The hull takes tin cables, so the quest for the cables comes first (#19).
        self.assertEqual(quests["hull"]["after"], ["insulator", "cable"])
        text = " ".join(gate["text"])
        for part in ("every LV and MV machine hull takes two", "chisel", "smooth stone", "mechanical chisel", "filter"):
            self.assertIn(part.lower(), text.lower())
        mv = {q["key"]: q for q in importlib.import_module("chapters.mv").QUESTS}
        self.assertIn("two stone insulators", " ".join(mv["mv_hull"]["text"]))

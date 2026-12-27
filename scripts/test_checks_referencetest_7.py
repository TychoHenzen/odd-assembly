# ruff: noqa: F401,F811
from test_checks_shared import item, unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart7(ReferenceTestFixture, unittest.TestCase):
    def test_the_ae2_gear_quest_teaches_facades_and_gates_what_needs_them(self):
        from chapters import ae2

        quests = {entry["key"]: entry for entry in ae2.QUESTS}
        facades = quests["facades"]
        self.assertEqual(
            (facades["shape"], facades["tasks"], facades["after"]), ("gear", [item("ae2:facade", 4)], ["patterns"])
        )
        words = " ".join(facades["text"])
        for part in (
            "cable anchor on each of its four sides",
            "pattern provider takes one",
            "molecular assembler",
            "hides the cable behind that block's look",
        ):
            self.assertIn(part, words)
        for key in ("assembler", "autocraft"):
            self.assertIn("facades", quests[key]["after"], key)

    def test_the_pocket_gear_quest_teaches_facade_covers_and_gates_the_walls(self):
        from chapters import pocket

        quests = {entry["key"]: entry for entry in pocket.QUESTS}
        covers = quests["facade_covers"]
        self.assertEqual(
            (covers["shape"], covers["tasks"], covers["after"]), ("gear", [item("gtceu:facade_cover", 4)], ["anchor"])
        )
        words = " ".join(covers["text"])
        for part in (
            "iron plate and any full block",
            "Each 8 walls take one",
            "molecular assembler",
            "mechanical crafters",
            "side of a GregTech machine",
        ):
            self.assertIn(part, words)
        self.assertIn("facade_covers", quests["walls"]["after"])
        self.assertIn("polished deepslate and one facade cover", " ".join(quests["walls"]["text"]))

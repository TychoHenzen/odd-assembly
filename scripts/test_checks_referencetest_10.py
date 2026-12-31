# ruff: noqa: F401,F811
from test_checks_shared import gen_quests, importlib, unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart10(ReferenceTestFixture, unittest.TestCase):
    def test_the_storage_guide_names_the_four_tables_and_the_quests_for_the_big_ones(self):
        _, quests = self.guide("storage")
        from chapters import odd2

        words = " ".join(quests["tables"]["text"])
        titles = {entry["key"]: entry["title"] for entry in odd2.QUESTS}
        for tier, table in (("LV", "basic"), ("MV", "advanced"), ("EV", "elite"), ("LuV", "ultimate")):
            self.assertRegex(words, rf"The {table} table, \dx\d, belongs to {tier}\.")
        for key in ("extended", "advanced_table"):
            self.assertIn(titles[key], words)

    def test_the_storage_guide_asks_for_nothing_that_the_main_line_asks_for(self):
        _, quests = self.guide("storage")
        # The main line quests keep the drawers, upgrades and tables that this guide does not repeat.
        main = set()
        for key in ("steam", "sifting", "lv", "mv", "odd2"):
            module = importlib.import_module(f"chapters.{key}")
            main |= set(self.asked({entry["key"]: entry for entry in module.QUESTS}))
        self.assertEqual(set(self.asked(quests)) & main, set())

    def test_the_quests_that_exist_keep_their_chapter_and_their_key_so_progress_stays(self):
        kept = (
            ("steam", "water_wheel", "062B6EADDBCF3508"),
            ("miniature", "turtle", "7CEE3C7926847FDA"),
            ("sifting", "drawers", "360D6108353546B3"),
            ("odd2", "advanced_table", "62E8EA65021B70F1"),
        )
        for chapter, key, number in kept:
            module = importlib.import_module(f"chapters.{chapter}")
            self.assertIn(key, [entry["key"] for entry in module.QUESTS])
            self.assertEqual(gen_quests.qid(chapter, key), number)

    def test_generated_ids_fit_in_a_signed_number(self):
        for number in range(200):
            self.assertLess(int(gen_quests.qid("chapter", str(number)), 16), 2**63)

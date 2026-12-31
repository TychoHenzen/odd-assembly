# ruff: noqa: F401,F811
from test_checks_shared import check, fluid, gen_quests, item, os, quest, reward, unittest
from test_checks_support_generatortest import GeneratorTestFixture


class GeneratorTestPart2(GeneratorTestFixture, unittest.TestCase):
    def test_writes_routes_and_choices(self):
        self.assertEqual(self.run_generator()[0], 0)
        either = self.read("chapters/two.snbt")["quests"][1]
        self.assertEqual(
            [either[name] for name in ("dependency_requirement", "subtitle", "shape", "size", "optional")],
            ["one_completed", "Sub", "gear", 2, True],
        )
        picked = self.read("chapters/one.snbt")["quests"][0]["rewards"][-1]
        counts = [given["count"] for given in picked["table_data"]["rewards"]]
        self.assertEqual((picked["type"], counts), ("choice", [3, 1]))
        # The reward keeps its ID when the coins before it change.
        self.assertEqual(picked["id"], gen_quests.qid("one", "start", "choice", "0"))

    def test_writes_nothing_when_something_is_wrong(self):
        quests = self.modules["one"].QUESTS
        for bad, text in (
            (quest("x", "X", 0, 0, item("a:no")), "unknown item"),
            (quest("x", "X", 0, 0, fluid("a:no")), "unknown fluid"),
            (quest("x", "X", 0, 0, check(), after=["two/no"]), "unknown dependency"),
            (quest("x", "X", 0, 0, check(), after=["x"]), "depends on itself"),
            (quest("start", "X", 0, 0, check()), "used twice"),
            (quest("x", "X", 9, 9, check()), "teaches nothing"),
            (quest("x", "X", 0, 0.5, check()), "covers start"),
            (quest("x", "X", 9, 9, check(), after=["start"], any_of=True), "choice of routes"),
            (quest("x", "X", 9, 9, check(), shape="blob"), "unknown shape"),
            (quest("x", "X", 9, 9, check(), choice=[reward("a:dirt")]), "choice of one"),
            (quest("x", "X\u2014", 9, 9, check(), text="T"), "non-ASCII"),
        ):
            with self.subTest(text):
                self.modules["one"].QUESTS = quests + [bad]
                code, output = self.run_generator()
                self.assertEqual(code, 1)
                self.assertIn(text, output)
                self.assertFalse(os.path.exists(os.path.join(self.root, "config")))

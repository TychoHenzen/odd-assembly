# ruff: noqa: F401,F811
from test_checks_shared import check, gate, os, quest, unittest
from test_checks_support_generatortest import GeneratorTestFixture


class GeneratorTestPart3(GeneratorTestFixture, unittest.TestCase):
    def test_refuses_a_layout_that_breaks_a_rule(self):
        quests = self.modules["one"].QUESTS
        for bad, text, direction in (
            (gate("big", "Big", 0, 1.2, check(), text="T"), "one/big: covers start at drawn size", "right"),
            (
                quest("far", "Far", 4, 0, check(), after=["start"], text="T"),
                "one/far: the line from start runs under other",
                "right",
            ),
            (
                quest("back", "Back", -3, 0, check(), after=["one/start"], text="T"),
                "one/back: stands left of or level with start",
                "right",
            ),
            (
                quest("up", "Up", 5, -2, check(), after=["start"], text="T"),
                "one/up: stands above or level with start",
                "down",
            ),
        ):
            with self.subTest(text):
                self.modules["one"].QUESTS = quests + [bad]
                self.modules["one"].DIRECTION = direction
                code, output = self.run_generator()
                self.assertEqual(code, 1)
                self.assertIn(text, output)
                self.assertFalse(os.path.exists(os.path.join(self.root, "config")))

    def test_refuses_lines_that_cross_unless_the_book_hides_them(self):
        crossing = [
            quest("a", "A", 0, 4, check(), text="T"),
            quest("b", "B", 0, 6, check(), text="T"),
            quest("c", "C", 4, 6, check(), after=["a"], text="T"),
            quest("d", "D", 4, 4, check(), after=["b"], text="T"),
        ]
        self.modules["one"].QUESTS += crossing
        code, output = self.run_generator()
        self.assertEqual(code, 1)
        self.assertIn("one/", output)
        self.assertIn("the line from a crosses the line from b to d", output)
        self.assertFalse(os.path.exists(os.path.join(self.root, "config")))
        # The lines into a quest that hides them do not count, but the quest keeps its prerequisite.
        crossing[3]["hide_lines"] = True
        self.assertEqual(self.run_generator()[0], 0)
        self.assertEqual(self.read("chapters/one.snbt")["quests"][-1]["hide_dependency_lines"], True)

    def test_refuses_hidden_lines_that_would_not_cross(self):
        self.modules["one"].QUESTS.append(
            quest("hidden", "Hidden", 4, 2, check(), after=["start"], hide_lines=True, text="T")
        )
        code, output = self.run_generator()
        self.assertEqual(code, 1)
        self.assertIn("one/hidden: hides prerequisite lines that cross nothing", output)

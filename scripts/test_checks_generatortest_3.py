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

    def test_refuses_crossing_until_planar_layout_is_redrawn(self):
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
        crossing[3]["hide_lines"] = True
        code, output = self.run_generator()
        self.assertEqual(code, 1)
        self.assertIn("hidden lines require a nonplanarity proof", output)
        crossing[3]["hide_lines"] = False
        crossing[2]["y"], crossing[3]["y"] = 4, 6
        self.assertEqual(self.run_generator()[0], 0)
        self.assertFalse(any(q["hide_lines"] for q in crossing))

    def test_soft_layout_generator_accepts_vertical_and_backward_but_not_avoidable_hiding(self):
        module = self.modules["one"]
        module.SOFT_DIRECTION = True
        start, other = module.QUESTS
        start["x"], other["x"] = 4, 0
        module.QUESTS = [start,
                         quest("vertical", "Vertical", 4, 3, check(), after=["start"], text="T"),
                         quest("backward", "Backward", 1, 3, check(), after=["vertical"], text="T"), other]
        code, output = self.run_generator()
        self.assertEqual(code, 0, output)
        module.QUESTS[2]["hide_lines"] = True
        code, output = self.run_generator()
        self.assertEqual(code, 1)
        self.assertIn("hidden lines disconnect", output)
        module.QUESTS[2]["hide_lines"] = False
        module.QUESTS[2]["after"] = ["start"]
        module.QUESTS[2]["x"], module.QUESTS[2]["y"] = 4, 6
        code, output = self.run_generator()
        self.assertEqual(code, 1)
        self.assertIn("overlapping rays", output)

    def test_refuses_hidden_lines_that_would_not_cross(self):
        self.modules["one"].QUESTS.append(
            quest("hidden", "Hidden", 4, 2, check(), after=["start"], hide_lines=True, text="T")
        )
        code, output = self.run_generator()
        self.assertEqual(code, 1)
        self.assertIn("one/hidden: hidden lines require a nonplanarity proof", output)

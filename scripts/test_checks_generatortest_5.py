# ruff: noqa: F401,F811
from test_checks_shared import check, layout, quest
from test_checks_shared import unittest
from test_checks_support_generatortest import GeneratorTestFixture


class GeneratorTestPart5(GeneratorTestFixture, unittest.TestCase):
    def test_hidden_planar_line_is_rejected_even_when_it_passes_under_an_icon(self):
        self.modules["one"].QUESTS = [
            quest("start", "Start", 0, 0, check(), text="T"),
            quest("middle", "Middle", 2, 2, check(), text="T"),
            quest("hidden", "Hidden", 4, 4, check(), after=["start"], text="T", hide_lines=True),
        ]
        modules = {"one": self.modules["one"]}
        self.assertTrue(any("nonplanarity proof" in problem
                            for problem in layout.layout_problems(modules)))
        quests = self.modules["one"].QUESTS
        quests[1]["y"] = 4
        quests[2]["hide_lines"] = False
        self.assertEqual(list(layout.layout_problems(modules)), [])

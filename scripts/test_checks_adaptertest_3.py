# ruff: noqa: F401,F811
from test_checks_shared import Slot, unittest
from test_checks_support_adaptertest import AdapterTestFixture


class AdapterTestPart3(AdapterTestFixture, unittest.TestCase):
    def test_sequenced_assembly_repeats_its_steps_and_ignores_scrap(self):
        slots, made = self.adapt(
            {
                "type": "create:sequenced_assembly",
                "ingredient": {"item": "a:plate"},
                "loops": 5,
                "transitionalItem": {"item": "a:unfinished"},
                "sequence": [
                    {"type": "create:deploying", "ingredients": [{"item": "a:unfinished"}, {"item": "a:cog"}]},
                    {"type": "create:pressing", "ingredients": [{"item": "a:unfinished"}]},
                ],
                "results": [{"item": "a:mechanism", "chance": 120.0}, {"item": "a:scrap", "chance": 8.0}],
            }
        )
        self.assertEqual(self.used(slots), {"a:plate": 1, "a:cog": 5})
        self.assertEqual(self.kept(slots), {"create:deployer": 1, "@rotation": 1, "create:mechanical_press": 1})
        self.assertEqual(made, [("a:mechanism", 1)])

    def test_the_runic_altar_gives_runes_back(self):
        slots, made = self.adapt(
            {
                "type": "botania:runic_altar",
                "ingredients": [{"item": "botania:rune_water"}, {"item": "a:dirt"}],
                "mana": 8000,
                "output": {"item": "botania:rune_spring", "count": 1},
            }
        )
        self.assertEqual(self.used(slots), {"botania:livingrock": 1, "a:dirt": 1})
        self.assertLessEqual({"@mana", "botania:rune_water", "botania:runic_altar"}, self.kept(slots).keys())
        self.assertEqual(made, [("botania:rune_spring", 1)])

    def test_botania_reads_blocks(self):
        slots, made = self.adapt(
            {"type": "botania:pure_daisy", "input": {"type": "tag", "tag": "a:logs"}, "output": {"name": "a:living"}}
        )
        self.assertIn(Slot(("a:oak", "a:birch"), 1, True), slots)
        self.assertEqual(made, [("a:living", 1)])
        slots, _ = self.adapt(
            {
                "type": "botania:mana_infusion",
                "input": {"item": "a:dirt"},
                "catalyst": {"type": "block", "block": "a:wire"},
                "output": {"item": "a:stone"},
            }
        )
        self.assertIn("a:dust", self.kept(slots))

    def test_botania_wrappers_hold_other_recipes(self):
        _, made = self.adapt(
            {
                "type": "botania:gog_alternation",
                "gog": {},
                "base": {
                    "type": "botania:petal_apothecary",
                    "reagent": {"item": "a:seed"},
                    "ingredients": [{"item": "a:petal"}],
                    "output": {"item": "a:flower"},
                },
            }
        )
        self.assertEqual(made, [("a:flower", 1)])

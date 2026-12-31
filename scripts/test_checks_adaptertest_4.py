# ruff: noqa: F401,F811
from test_checks_shared import need, unittest
from test_checks_support_adaptertest import AdapterTestFixture


class AdapterTestPart4(AdapterTestFixture, unittest.TestCase):
    def test_blood_magic_asks_for_a_strong_enough_altar_orb_and_gem(self):
        slots, _ = self.adapt(
            {"type": "bloodmagic:altar", "upgradeLevel": 2, "input": {"item": "a:dirt"}, "output": {"item": "a:stone"}}
        )
        self.assertIn(need("@altar:2"), slots)
        slots, _ = self.adapt(
            {
                "type": "bloodmagic:alchemytable",
                "upgradeLevel": 3,
                "input": [{"item": "a:dirt"}],
                "output": {"item": "a:stone"},
            }
        )
        self.assertIn(
            need("bloodmagic:magicianbloodorb", "bloodmagic:masterbloodorb", "bloodmagic:archmagebloodorb"), slots
        )
        slots, _ = self.adapt(
            {
                "type": "bloodmagic:soulforge",
                "minimumDrain": 300.0,
                "drain": 4.0,
                "input0": {"item": "a:dirt"},
                "output": {"item": "a:stone"},
            }
        )
        self.assertIn(need("bloodmagic:soulgemcommon", "bloodmagic:soulgemgreater"), slots)

    def test_blood_magic_reads_byproducts_and_effects(self):
        recipe = {
            "type": "bloodmagic:arc",
            "input": {"item": "a:dirt"},
            "inputsize": 2,
            "tool": {"item": "a:tool"},
            "output": {"item": "a:stone"},
            "addedoutput": [
                {"type": {"item": "a:gold"}, "chance": 0.5, "mainchance": 0.0},
                {"type": {"item": "a:never"}, "chance": 0.0, "mainchance": 0.0},
            ],
        }
        slots, made = self.adapt(recipe)
        self.assertEqual(self.used(slots), {"a:dirt": 2})
        self.assertEqual(made, [("a:stone", 1), ("a:gold", 1)])
        self.assertEqual(self.adapt({"type": "bloodmagic:array", "output": {"item": "minecraft:bedrock"}}), ([], []))

    def test_a_crafting_grid_gives_a_blood_orb_back(self):
        slots, _ = self.adapt(
            {
                "type": "minecraft:crafting_shapeless",
                "result": {"item": "a:stone"},
                "ingredients": [{"item": "a:dirt"}, {"type": "bloodmagic:bloodorb", "orb_tier": 4}],
            }
        )
        self.assertIn(need("bloodmagic:masterbloodorb", "bloodmagic:archmagebloodorb"), slots)

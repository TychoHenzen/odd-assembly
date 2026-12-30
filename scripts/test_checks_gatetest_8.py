# ruff: noqa: F401,F811
from test_checks_shared import HERE, gate, importlib, json, os, unittest, world_sites
from test_checks_support_gatetest import GateTestFixture


class GateTestPart8(GateTestFixture, unittest.TestCase):
    def test_the_quest_book_has_a_gate_for_each_station_that_teaches_hand_and_automation(self):
        lv = {q["key"]: q for q in importlib.import_module("chapters.lv").QUESTS}
        mv = {q["key"]: q for q in importlib.import_module("chapters.mv").QUESTS}
        for quests, key, part, words in (
            (lv, "slug", "odd:carbon_slug", ("campfire", "turtle", "bake")),
            (mv, "smoke", "odd:smoked_sawdust", ("smoker", "hopper")),
            (mv, "temper", "odd:tempered_rod", ("blast furnace", "hopper")),
            (mv, "plunger", "odd:forged_plunger", ("smithing table", "molecular assembler", "pattern")),
        ):
            with self.subTest(key):
                gate = quests[key]
                self.assertEqual(gate["shape"], "gear")
                self.assertIn(part, json.dumps(gate["tasks"]))
                text = " ".join(gate["text"]).lower()
                for word in words:
                    self.assertIn(word, text)
                self.assertIn("to automate it", text)
        self.assertIn("slug", lv["circuit"]["after"])
        self.assertIn("smoke", mv["good_circuit"]["after"])
        self.assertIn("temper", mv["mv_motor"]["after"])
        self.assertIn("plunger", mv["mv_assembler"]["after"])

    def test_the_world_test_builds_a_smoker_a_blast_furnace_and_a_campfire_and_wants_their_parts(self):
        built = world_sites()[1]
        commands = "\n".join(built.commands)
        for block in ("minecraft:smoker[", "minecraft:blast_furnace[", "minecraft:campfire[lit=true]"):
            self.assertIn(block, commands)
        wanted = {want["item"] for chest in built.chests for want in chest["wants"]}
        self.assertLessEqual({"odd:smoked_sawdust", "odd:tempered_rod", "odd:carbon_slug"}, wanted)

    def test_the_world_test_runs_a_turtle_that_bakes_slugs_with_a_program_that_exists(self):
        built = world_sites()[1]
        self.assertIn("bake 4", [job for turtle in built.turtles for job in turtle["jobs"]])
        self.assertEqual(self.slug_count(built), 4)
        self.assertTrue(
            os.path.isfile(
                os.path.join(
                    os.path.dirname(HERE),
                    "kubejs",
                    "data",
                    "computercraft",
                    "lua",
                    "rom",
                    "programs",
                    "turtle",
                    "bake.lua",
                )
            )
        )

    def slug_count(self, built):
        expected = [want for chest in built.chests for want in chest["wants"]]
        return sum(want["count"] for want in expected if want["item"] == "odd:carbon_slug")

    def test_the_magnetic_rod_world_test_supplies_and_expects_sixteen_rods(self):
        built = world_sites()[1]
        commands = "\n".join(built.commands)
        self.assertIn("with gtceu:steel_rod 16", commands)
        expected = [want for chest in built.chests for want in chest["wants"]]
        magnetic_rods = [want["count"] for want in expected if want["item"] == "gtceu:magnetic_steel_rod"]
        self.assertEqual(magnetic_rods, [16])
        storm = os.path.join(HERE, "test-turtles", "datapack", "data", "odd_test", "functions", "storm.mcfunction")
        with open(storm, encoding="utf-8") as file:
            commands = file.read()
        self.assertIn('if entity @e[type=minecraft:item', commands)
        self.assertIn("schedule function odd_test:storm 1s", commands)

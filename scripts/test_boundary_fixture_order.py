"""The staged guard prelude must complete before the relocated starter fixtures."""
from pathlib import Path
import unittest
from test_fixture_placement import plan, sites
import tempfile

ROOT = Path(__file__).parent
FUNCTIONS = ROOT / "test-turtles/datapack/data/odd_test/functions"


class BoundaryFixtureOrderTest(unittest.TestCase):
    def test_guard_runs_and_restores_before_actual_origin_is_verified(self):
        helper = (ROOT / "test-turtles/fixture-run.ps1").read_text()
        sequence = ["odd_test_turtle_area_basic", "odd_test:guard_load", "ODD_TURTLE_GUARD READY",
                    "end boundary_guard", "OUTSIDE_AIR", "INSIDE_PLACED", "shutdown #906",
                    "odd_test:guard_stop", "odd_test_turtle_area_restore"]
        self.assertEqual(sorted(sequence, key=helper.index), sequence)
        runner = (ROOT / "test-turtles.ps1").read_text()
        self.assertLess(runner.index("$commands += Boundary-Commands"), runner.index("'function odd_test:load'"))
        self.assertIn("ODD_TURTLE_ORIGIN verified starter chunk 0,0", runner)
        load, stop = ((FUNCTIONS / f"guard_{name}.mcfunction").read_text() for name in ("load", "stop"))
        self.assertIn("execute store result score guard_stage odd_test run odd_test_turtle_area_basic", helper)
        self.assertNotIn("odd_test_turtle_area_basic", load)
        self.assertIn("if score guard_stage odd_test matches 1 run forceload add 4031 4000 4032 4001", load)
        self.assertIn("schedule clear", stop)
        self.assertNotIn("odd_test_turtle_area_restore", stop)
        self.assertIn("ODD_TURTLE_AREA RESTORED", helper)

    def test_exact_guard_targets_and_normal_fixture_handoff_remain_separate(self):
        guard = (FUNCTIONS / "guard.mcfunction").read_text()
        for command in ("setblock 4032 100 4000 minecraft:stone", "setblock 4031 100 4001 minecraft:stone",
                        "setblock 4032 101 4000 minecraft:air", "setblock 4031 101 4001 minecraft:air"):
            self.assertIn(command, guard)
        self.assertIn("ComputerId:906", guard)
        self.assertIn("facing=east", guard)
        with tempfile.TemporaryDirectory() as output:
            files, evidence = plan("basic", output)
        self.assertNotIn("ComputerId:906", files["build"])
        self.assertIn("execute store result score origin odd_test run odd_test_origin", files["load"])
        self.assertTrue(files["build"].rstrip().endswith("say ODD_TURTLE_FIXTURE READY basic"))
        self.assertIn({"id": 906, "jobs": ["boundary_guard"], "done": "end boundary_guard"}, evidence["turtles"])

    def test_fresh_field_handoff_validates_arguments_before_real_crafts(self):
        with tempfile.TemporaryDirectory() as output:
            files, evidence = plan("fields", output)
        self.assertTrue(files["build"].rstrip().endswith("say ODD_TURTLE_FIXTURE READY fields"))
        self.assertEqual(evidence["turtles"][sites.FIELD_NAMES.index("ev_motor_core")]["id"], 917)
        startup = (ROOT / "test-turtles/startup.lua").read_text()
        self.assertLess(startup.index('fs.exists("/fixture.ready")'), startup.index("turtle.placeUp()"))
        self.assertIn('pcall(field, "ev_motor_core", count)', startup)
        self.assertIn("checkFieldCounts() and shell.run(job)", startup)
        runner = (ROOT / "test-turtles.ps1").read_text()
        self.assertIn('Confirm-FixtureReady "ODD_TURTLE_FIXTURE READY $Group"', runner)
        self.assertIn("PASS field batch argument validation", runner)
        self.assertIn("Field 1 gave 2 odd:ev_motor_core.", runner)
        self.assertIn("Field 2 gave 2 odd:ev_motor_core.", runner)

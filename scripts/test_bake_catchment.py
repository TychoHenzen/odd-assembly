"""The campfire fixture retains its native drops, including upward-ejected slugs."""

import tempfile
import unittest

from test_fixture_placement import plan


class _BakeCatchmentTest(unittest.TestCase):
    def test_bake_shell_and_real_job_are_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            files, evidence = plan("world", folder)
        build = files["build"].splitlines()
        self.check_shell(build)
        self.check_real_job(build, evidence)

    def check_shell(self, build):
        shell = (
            "fill 9 246 11 11 246 13 minecraft:stone",
            "fill 9 247 11 11 248 11 minecraft:glass",
            "fill 9 247 13 11 248 13 minecraft:glass",
            "fill 9 247 12 9 248 12 minecraft:glass",
            "fill 11 247 12 11 248 12 minecraft:glass",
            "fill 9 249 11 11 249 13 minecraft:glass",
        )
        for command in shell:
            self.assertIn(command, build)
        fire = build.index("setblock 10 246 12 minecraft:campfire[lit=true]")
        self.assertTrue(all(build.index(command) < fire for command in shell))

    def check_real_job(self, build, evidence):
        self.assertIn("setblock 10 248 12 minecraft:chest", build)
        self.assertIn("item replace block 10 248 12 container.0 with gtceu:charcoal_dust 4", build)
        turtle = next(entry for entry in evidence["turtles"] if entry["id"] == 920)
        self.assertEqual(turtle["jobs"], ["bake 4"])
        self.assertEqual(turtle["done"], "end bake 4")
        chest = next(entry for entry in evidence["chests"] if entry["at"] == "10 248 12")
        self.assertEqual(chest["wants"], [{"item": "odd:carbon_slug", "count": 4}])

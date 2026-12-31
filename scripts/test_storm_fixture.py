"""Keep scheduled test lightning tied to the actual fixture sites and their inputs."""

import tempfile
import unittest

from test_fixture_placement import plan, sites


class StormFixtureTest(unittest.TestCase):
    def test_strikes_only_when_each_site_has_its_raw_input(self):
        for group, rod, raw in (
            ("basic", (4014, 100, 4013), "gtceu:certus_quartz_gem"),
            ("world", (4086, 100, 4009), "gtceu:steel_rod"),
        ):
            with self.subTest(group=group), tempfile.TemporaryDirectory() as output:
                files, _ = plan(group, output)
                build = files["build"]
                x, y, z = map(int, sites.placement.point(group, rod))
                self.assertIn(f"setblock {x} {y} {z} minecraft:lightning_rod", build)
                self.assertIn(raw, build)
                trigger = (
                    f"execute if block {x} {y} {z} minecraft:lightning_rod if entity "
                    f'@e[type=minecraft:item,x={x},y={y},z={z},distance=..2,nbt={{Item:{{id:"{raw}"}}}}] '
                    f"run summon minecraft:lightning_bolt {x}.5 {y + 1} {z}.5"
                )
                self.assertIn(trigger, files["storm"].splitlines())
                self.assertIn("schedule function odd_test:storm", build)
                self.assertIn("schedule function odd_test:storm 1s", files["storm"].splitlines())


if __name__ == "__main__":
    unittest.main()

"""Validate the actual test datapack, not just its logical draft coordinates."""

import contextlib
import io
import json
import math
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest

TURTLES = Path(__file__).parent / "test-turtles"
sys.path.insert(0, str(TURTLES))
import sites  # noqa: E402

COORD = re.compile(r"(?<![\w.:+-])(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)(?![\w.])")
CLEAR = re.compile(r"^fill 0 (\d+) 0 15 (\d+) 15 minecraft:air$")


def plan(group, folder):
    path = Path(folder) / group
    shutil.copytree(TURTLES / "datapack/data/odd_test/functions", path)
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        sites.main(group, path)
    return {f.stem: f.read_text() for f in path.glob("*.mcfunction")}, json.loads(output.getvalue())

def points(line):
    return [tuple(map(float, match.groups())) for match in COORD.finditer(line)]

def starter(point):
    x, y, z = point
    return 0 <= x < 16 and 96 <= y <= 319 and 0 <= z < 16


def actual_lines(files):
    for key in ("build", "feed", "anvil", "refill", "storm"):
        for line in files[key].splitlines():
            if line and not line.startswith(("#", "execute in compactmachines:")):
                yield line


class FixturePlacementTest(unittest.TestCase):
    def test_all_generated_fixture_stories_fit_and_do_not_overlap(self):
        ranges = []
        with tempfile.TemporaryDirectory() as folder:
            for group, count in (("basic", 2), ("fields", 9), ("world", 4)):
                files, evidence = plan(group, folder)
                self.assertIn("forceload add 0 0 15 15", files["load"])
                self.assertIn("execute store success score origin odd_test run odd_test_origin", files["load"])
                self.assertIn("execute if loaded 0 100 0", files["wait"])
                clear = [tuple(map(int, match.groups())) for line in files["build"].splitlines()
                         if (match := CLEAR.fullmatch(line))]
                self.assertEqual(len(clear), count)
                ranges.extend(clear)
                self.check_positions(files, evidence)
        ordered = sorted(ranges)
        self.assertTrue(all(left[1] < right[0] for left, right in zip(ordered, ordered[1:])))

    def check_positions(self, files, evidence):
        for line in actual_lines(files):
            coordinates = points(line)
            self.assertTrue(all(map(starter, coordinates)), line)
            self.check_fill(line, coordinates)
        for entry in evidence["chests"] + evidence["ground"]:
            if not entry.get("inside"):
                self.assertTrue(starter(tuple(map(float, entry["at"].split()))), entry)

    def check_fill(self, line, coordinates):
        if not line.startswith("fill "):
            return
        self.assertEqual(len(coordinates), 2, line)
        volume = math.prod(abs(a - b) + 1 for a, b in zip(*coordinates))
        self.assertLessEqual(volume, 32768, line)

    def test_fields_projectors_and_linked_proxies_share_each_center(self):
        with tempfile.TemporaryDirectory() as folder:
            files, evidence = plan("fields", folder)
        self.assertEqual(len(evidence["turtles"]), 9)
        proxies = [line for line in files["build"].splitlines() if "with compactcrafting:match_proxy" in line]
        for index, name in enumerate(sites.FIELD_NAMES):
            self.check_field(files["build"], proxies[index], (index, name))
        ev_chest = evidence["chests"][sites.FIELD_NAMES.index("ev_motor_core")]
        self.assertIn({"item": "odd:ev_motor_core", "count": 4}, ev_chest["wants"])

    def check_field(self, build, proxy, index_and_name):
        index, name = index_and_name
        y = 101 + 12 * index
        radius = len(sites.FIELDS[name]["layers"]) + 1
        for x, z in ((8 - radius, 8), (8 + radius, 8), (8, 8 - radius), (8, 8 + radius)):
            self.assertIn(f"setblock {x} {y} {z} compactcrafting:field_projector", build)
        self.assertIn(f"X:8,Y:{y},Z:8", proxy)
        self.assertIn(f"setblock 8 {y + radius // 2 + 1} 8 computercraft:turtle_", build)

    def test_cross_story_commands_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "crosses stories"):
            sites.placement.command("fields", "fill 4032 96 4000 4175 110 4015 minecraft:air")

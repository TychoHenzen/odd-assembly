# ruff: noqa: F401,F811
from test_checks_shared import HERE, os, server_scripts
from test_checks_shared import unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart7(GateTestFixture, unittest.TestCase):
    def test_each_station_makes_one_part_that_a_gtceu_recipe_takes_and_nothing_else_makes(self):
        stations_js = server_scripts()["stations.js"]
        for station, part in (("campfireCooking", "carbon_slug"), ("smoking", "smoked_sawdust"),
                              ("blasting", "tempered_rod"), ("smithing", "forged_plunger")):
            self.assertIn(f"event.{station}('odd:{part}'", stations_js)
        for output in ("gtceu:resistor", "gtceu:mv_electric_motor", "gtceu:mv_electric_piston"):
            self.assertIn(f"event.remove({{ output: '{output}' }})", stations_js)
        text = " ".join(stations_js.split())
        for part in ("odd:carbon_slug'", "odd:tempered_rod'", "odd:forged_plunger'"):
            self.assertIn(part, text)
        boards = " ".join(server_scripts()["phenolic_boards.js"].split())
        self.assertIn("'2x odd:smoked_sawdust', 'bloodmagic:blankslate'", boards)
        self.assertIn("event.add(clickable, 'minecraft:campfire')", stations_js)

    def test_the_parts_of_the_stations_have_a_name_and_a_picture(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "startup_scripts", "parts.js"), encoding="utf-8") as file:
            parts = file.read()
        for part in ("carbon_slug", "smoked_sawdust", "tempered_rod", "forged_plunger"):
            self.assertIn(f"part('{part}'", parts)
            pictures = os.path.join(root, "kubejs", "assets", "odd", "textures", "item")
            self.assertTrue(os.path.isfile(os.path.join(pictures, part + ".png")))

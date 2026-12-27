# ruff: noqa: F401,F811
from test_checks_shared import book, importlib, unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart8(ReferenceTestFixture, unittest.TestCase):
    def test_the_create_guide_opens_after_the_water_wheel_and_teaches_nine_parts(self):
        module, quests = self.guide("create")
        book = importlib.import_module("chapters")
        self.assertEqual((module.TITLE, module.GROUP), ("Create", "guides"))
        self.assertEqual(book.GROUPS[book.GROUPS.index(("milestone2", "The Main Line: High Voltage")) + 1][0], "guides")
        self.assertIn("guide_create", book.CHAPTERS)
        steam_waits = {name for entry in quests.values() for name in entry["after"] if name.startswith("steam/")}
        self.assertEqual(steam_waits, {"steam/water_wheel", "steam/precision", "steam/crafters"})
        self.assertEqual(quests["gearbox"]["after"], ["steam/water_wheel"])
        self.assertEqual(quests["belt"]["after"], ["steam/water_wheel"])
        self.assertLessEqual(
            {
                "create:gearbox",
                "create:stressometer",
                "create:belt_connector",
                "create:andesite_funnel",
                "create:brass_tunnel",
                "create:mechanical_arm",
                "create:mechanical_pump",
                "create:fluid_pipe",
                "create:mechanical_bearing",
                "create:super_glue",
                "create:mechanical_drill",
            },
            set(self.asked(quests)),
        )
        for entry in quests.values():
            self.assertTrue(entry["text"], entry["key"])

    def test_the_create_guide_asks_for_nothing_the_steam_age_asks_for_and_waits_for_what_it_needs(self):
        _, quests = self.guide("create")
        from chapters import steam

        self.assertEqual(set(self.asked(quests)) & set(self.asked({e["key"]: e for e in steam.QUESTS})), set())
        # The arm is made from a precision mechanism and a brass casing, which the Steam Age asks for.
        self.assertLessEqual({"steam/precision", "steam/crafters"}, set(quests["arm"]["after"]))

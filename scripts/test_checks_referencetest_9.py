# ruff: noqa: F401,F811
from test_checks_shared import importlib, unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart9(ReferenceTestFixture, unittest.TestCase):
    def test_the_turtle_guide_opens_after_the_turtle_and_names_ten_programs_with_their_quests(self):
        module, quests = self.guide("turtles")
        self.assertEqual((module.TITLE, quests["tools"]["after"][0]), ("Turtles", "miniature/turtle"))
        self.assertEqual(
            self.asked(quests), ["minecraft:diamond_pickaxe", "computercraft:disk_drive", "computercraft:disk"]
        )
        self.assertIn("edit", " ".join(quests["edit"]["text"]))
        self.assertIn("disk/", " ".join(quests["disk"]["text"]))
        words = " ".join(quests["programs"]["text"])
        setups = {
            "field": ("miniature", "automate"),
            "frames": ("miniature", "automate"),
            "tend": ("odd2", "kiln_line"),
            "dip": ("odd2", "pool_line"),
            "blast": ("odd2", "clad_line"),
            "diamonds": ("odd2", "diamond_turtle"),
            "strike": ("odd2", "storm_farm"),
            "certus": ("ae2", "charged_turtle"),
            "runes": ("botania", "rune_turtle"),
            "latex": ("steam", "latex_turtle"),
        }
        self.assertEqual(len(setups), 10)
        for program, (chapter, key) in setups.items():
            owner = importlib.import_module(f"chapters.{chapter}")
            found = [entry for entry in owner.QUESTS if entry["key"] == key]
            self.assertEqual(len(found), 1, program)
            self.assertRegex(words, rf"\b{program}\b")
            self.assertIn(found[0]["title"], words, program)
            self.assertIn(owner.TITLE, words, program)

    def test_the_storage_guide_opens_after_the_drawers_and_asks_for_the_upgrades_and_filters(self):
        module, quests = self.guide("storage")
        self.assertEqual((module.TITLE, quests["compacting"]["after"][0]), ("Storage and Tables", "sifting/drawers"))
        self.assertLessEqual(
            {
                "functionalstorage:compacting_drawer",
                "functionalstorage:void_upgrade",
                "functionalstorage:pusher_upgrade",
                "functionalstorage:puller_upgrade",
                "functionalstorage:fluid_1",
                "toms_storage:ts.inventory_cable_connector_filtered",
                "toms_storage:ts.item_filter",
                "toms_storage:ts.level_emitter",
            },
            set(self.asked(quests)),
        )
        self.assertIn("flint", " ".join(quests["void"]["text"]))

# ruff: noqa: F401,F811
from test_checks_shared import book, lines_behind, required_askers, unittest, waits
from test_checks_support_gatetest import GateTestFixture


class GateTestPart11(GateTestFixture, unittest.TestCase):
    def test_the_first_sifting_quests_wait_for_the_flint_mesh(self):
        # E1
        book, by_name = self.real_book()
        flint = by_name["1. The Island / Flint Mesh"].id
        for title in ("Iron Pieces", "Copper Pieces", "Tin Pieces"):
            self.assertIn(flint, by_name[f"2. Sifting for Metal / {title}"].after, title)

    def test_the_steam_forge_hammer_waits_for_the_quest_that_asks_for_the_anvil(self):
        # E2
        book, by_name = self.real_book()
        self.assertIn("minecraft:anvil", by_name["Crafting in the World / Cracking Stones"].keys)
        self.assertIn(
            by_name["Crafting in the World / Cracking Stones"].id,
            waits.waits_for(book)[by_name["3. Steam Age / Steam Forge Hammer"].id],
        )

    def test_the_lv_hull_comes_after_the_cables_and_no_cable_quest_after_the_hull(self):
        # E3
        book, by_name = self.real_book()
        hull = by_name["4. Low Voltage / LV Machine Hull"]
        askers = [other for other in book.values() if "gtceu:tin_single_cable" in other.keys]
        self.assertTrue(required_askers(askers, waits.waits_for(book)[hull.id]))
        for other in askers:
            self.assertNotIn(hull.id, lines_behind(book, other.id), other.where)

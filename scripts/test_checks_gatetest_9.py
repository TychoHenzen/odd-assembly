# ruff: noqa: F401,F811
from test_checks_shared import ENDLESS, PIECES_WITHOUT_MESH, Solver, essentials, held_by_masks, lost_by_a_ban, rule
from test_checks_shared import unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart9(GateTestFixture, unittest.TestCase):
    def test_essentials_equal_what_a_ban_of_each_key_takes_away(self):
        rules = [
            rule("mesh", ["a:log"], "a:mesh"),
            rule("pieces", ["a:mesh"], "a:pieces"),
            rule("ingot", ["a:pieces"], "a:ingot"),
            rule("ingot2", ["a:dust"], "a:ingot"),
            rule("plate", ["a:ingot"], "a:plate"),
            rule("machine", ["a:plate", "a:mesh"], "a:machine"),
            rule("grow", ["a:seed"], "a:crop"),
            rule("sow", ["a:crop"], "a:seed"),
            rule("fruit", ["a:crop", "a:ingot"], "a:fruit"),
        ]
        start = {"a:log": ENDLESS, "a:dust": ENDLESS, "a:seed": ENDLESS}
        solver = Solver(rules, start)
        tracked = {key: number for number, key in enumerate(sorted(solver.supply))}
        masks = essentials.essentials(solver, start, tracked)
        for banned in tracked:
            with self.subTest(banned):
                lost = lost_by_a_ban(Solver(rules, start, banned=[banned]), tracked)
                self.assertEqual(held_by_masks(masks, tracked, banned), lost)

    def test_a_quest_has_to_come_after_the_quest_that_asks_for_what_it_cannot_be_done_without(self):
        # E4: the line names the quest, the item and the quest it lacks.
        mesh, pieces = ("M", "Flint Mesh", ["a:mesh"]), ("P", "Iron Pieces", ["a:pieces"])
        self.assertEqual(self.order_problems(self.book(mesh, (*pieces, ["M"]))), [])
        self.assertEqual(self.order_problems(self.book(mesh, pieces)), [PIECES_WITHOUT_MESH])
        # Behind another quest also counts, and the first thing of the chain has no prerequisite.
        ingot = ("I", "Ingot", ["a:ingot"], ["P"])
        self.assertEqual(self.order_problems(self.book(mesh, (*pieces, ["M"]), ingot)), [])
        self.assertEqual(len(self.order_problems(self.book(mesh, pieces, ingot))), 2)

    def test_check_pack_exits_1_and_names_the_quest_the_item_and_the_quest_it_lacks(self):
        # E4 through check_pack.check: unhooking order_problems or losing its exit 1 fails this test.
        mesh, pieces = ("M", "Flint Mesh", ["a:mesh"]), ("P", "Iron Pieces", ["a:pieces"])
        code, text = self.run_check(self.book(mesh, pieces))
        self.assertEqual(code, 1)
        self.assertIn(PIECES_WITHOUT_MESH, text)
        code, text = self.run_check(self.book(mesh, (*pieces, ["M"])))
        self.assertEqual(code, 0)
        self.assertIn("PASS: no problems", text)

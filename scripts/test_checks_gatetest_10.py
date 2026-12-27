# ruff: noqa: F401,F811
from test_checks_shared import graph, unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart10(GateTestFixture, unittest.TestCase):
    def test_an_optional_quest_is_never_the_quest_to_wait_for_but_can_be_the_one_that_waits(self):
        mesh = ("M", "Mesh", ["a:mesh"], [], {"optional": True})
        self.assertEqual(self.order_problems(self.book(mesh, ("P", "Pieces", ["a:pieces"]))), [])
        # An optional quest can still be the one that waits.
        waiting = self.book(("M", "Mesh", ["a:mesh"]), ("P", "Pieces", ["a:pieces"], [], {"optional": True}))
        self.assertEqual(
            self.order_problems(waiting),
            [
                "the quest 1. One / Pieces cannot be done without a:mesh, which 1. One / Mesh asks for, "
                "and it does not come after that quest"
            ],
        )

    def test_quests_that_ask_for_the_same_thing_do_not_wait_for_each_other(self):
        # Each needs the thing that the other asks for, so one of them has to be first. A quest after either is fine.
        twins = [("A", "First Mesh", ["a:mesh"]), ("B", "Second Mesh", ["a:mesh"])]
        self.assertEqual(self.order_problems(self.book(*twins)), [])
        self.assertEqual(self.order_problems(self.book(*twins, ("P", "Pieces", ["a:pieces"], ["B"]))), [])
        self.assertEqual(len(self.order_problems(self.book(*twins, ("P", "Pieces", ["a:pieces"])))), 1)

    def test_quests_that_need_each_other_in_a_loop_share_a_component(self):
        found = graph.components({1: [2], 2: [3, 4], 3: [1], 4: []})
        self.assertEqual(found[1], found[2])
        self.assertEqual(found[2], found[3])
        self.assertNotEqual(found[1], found[4])

    def test_what_a_quest_asks_for_itself_is_not_something_it_waits_for(self):
        self.assertEqual(self.order_problems(self.book(("P", "Both", ["a:pieces", "a:mesh"]))), [])

    def test_a_quest_that_opens_with_one_of_several_routes_only_waits_for_what_all_routes_wait_for(self):
        mesh, route, other = ("M", "Mesh", ["a:mesh"]), ("R", "Route", ["a:dust"], ["M"]), ("S", "Other", ["a:dust"])
        either = ("E", "Either", ["a:pieces"], ["R", "S"], {"dependency_requirement": "one_completed"})
        self.assertEqual(len(self.order_problems(self.book(mesh, route, other, either))), 1)
        self.assertEqual(self.order_problems(self.book(mesh, route, (*other, ["M"]), either)), [])

    def test_the_shop_chapters_are_left_out(self):
        files = self.book(("M", "Mesh", ["a:mesh"]), shop=[("B", "Buy", ["a:pieces"])])
        self.assertEqual(self.order_problems(files), [])

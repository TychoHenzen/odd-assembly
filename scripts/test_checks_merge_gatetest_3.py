from test_checks_shared import re, server_scripts, unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestMainTests3(GateTestFixture, unittest.TestCase):
    def test_a_turtle_may_click_the_brewery_which_no_hopper_fills(self):
        clickable = re.search(r"const clickable = .*?\n.*?\n", server_scripts()["botania.js"]).group(0)
        self.assertIn("'botania:brewery'", clickable)

    def test_check_pack_exits_1_when_a_form_of_crafting_stops_gating(self):
        # E1 and E2 through check_pack.check: dropping the forms check or its exit 1 fails this test.
        book = self.book(("M", "Flint Mesh", ["a:mesh"]))
        problem = "the form alchemy table gates no quest item, because a player reaches them all without its recipes"
        code, text = self.run_check(book, [problem])
        self.assertEqual(code, 1)
        self.assertIn(problem, text)
        self.assertEqual(self.run_check(book)[0], 0)

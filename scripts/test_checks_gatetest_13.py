# ruff: noqa: F401,F811
from test_checks_shared import book
from test_checks_shared import unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart13(GateTestFixture, unittest.TestCase):
    def test_check_pack_exits_1_when_a_form_of_crafting_stops_gating(self):
        # E1 and E2 through check_pack.check: dropping the forms check or its exit 1 fails this test.
        book = self.book(("M", "Flint Mesh", ["a:mesh"]))
        problem = "the form alchemy table gates no quest item, because a player reaches them all without its recipes"
        code, text = self.run_check(book, [problem])
        self.assertEqual(code, 1)
        self.assertIn(problem, text)
        self.assertEqual(self.run_check(book)[0], 0)

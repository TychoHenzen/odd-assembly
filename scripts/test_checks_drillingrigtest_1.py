# ruff: noqa: F401,F811
from test_checks_shared import unittest
from test_checks_support_drillingrigtest import DrillingRigTestFixture


class DrillingRigTestPart1(DrillingRigTestFixture, unittest.TestCase):
    def test_pumps_the_veins_of_dimensions_a_player_can_reach(self):
        self.assertEqual(self.reachable(["gtceu:mv_energy_input_hatch", "@power:2"]), {"fluid:a:oil"})

    def test_needs_power_and_a_hatch_of_its_own_tier(self):
        self.assertEqual(self.reachable(["gtceu:mv_energy_input_hatch", "@power:1"]), set())
        self.assertEqual(self.reachable(["gtceu:ulv_energy_input_hatch", "@power:2"]), set())

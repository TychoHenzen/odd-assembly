"""An actual solver must demonstrate EV availability, not merely registered ingredients."""
import unittest
from types import SimpleNamespace

from checks.ev_network import BATCH_RECIPE
from checks.ev_network_reach import INPUTS, OUTPUTS, ev_network_reachability_problems
from checks.rules import Rule, Slot, need
from checks.solver import Solver

DUST, OXYGEN = INPUTS
RUN = "@run:gtceu:electric_blast_furnace:2:-1"
NATIVE = Rule(BATCH_RECIPE, [Slot((DUST,), 1, True), Slot((OXYGEN,), 3000, True), need(RUN)],
              [(key, 1) for key in sorted(OUTPUTS)])


def check(rules, start):
    return ev_network_reachability_problems(SimpleNamespace(rules=rules),
                                             lambda reach, banned: Solver(reach.rules, start, banned))


class EvNetworkReachTest(unittest.TestCase):
    def test_earlier_real_supplies_and_run_are_sufficient(self):
        self.assertEqual(check([NATIVE], {DUST: 1, OXYGEN: 3000, RUN: 1}), [])

    def test_registered_but_later_only_dust_is_not_ev_reachable(self):
        for later in ("@power:5", "@run:gtceu:macerator:5:-1", "gtceu:iv_machine_hull", *OUTPUTS,
                      "botania:orechid", "botania:alfheim_portal", "@built:gtceu:assembly_line"):
            rules = [NATIVE, Rule("later dust", [need(later)], [(DUST, 1)])]
            start = {later: 1, OXYGEN: 3000, RUN: 1}
            self.assertTrue(Solver(rules, start).reaches(DUST))
            self.assertTrue(check(rules, start), later)

    def test_input_quantity_and_real_run_fact_are_required(self):
        self.assertTrue(check([NATIVE], {DUST: 1, OXYGEN: 2999, RUN: 1}))
        self.assertTrue(check([NATIVE], {DUST: 1, OXYGEN: 3000}))
        self.assertTrue(check([NATIVE, NATIVE], {DUST: 1, OXYGEN: 3000, RUN: 1}))

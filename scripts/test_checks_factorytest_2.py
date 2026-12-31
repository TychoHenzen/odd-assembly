# ruff: noqa: F401,F811
from test_checks_shared import Slot, check_pack, collections, contextlib, factory, gates, io, mock, stations
from test_checks_shared import unittest
from test_checks_support_factorytest import FactoryTestFixture


class FactoryTestPart2(FactoryTestFixture, unittest.TestCase):
    def test_factory_report_compares_logic_cores_before_and_after_buffer_recipe(self):
        output = io.StringIO()
        with mock.patch.object(
                factory, "factory_demand", return_value=(collections.Counter({"odd:logic_core": 20}), {})):
            with contextlib.redirect_stdout(output):
                factory.print_factory(None, None, None)
        self.assertIn("Logic cores: 32 before/20 after (12 fewer).", output.getvalue())

    def test_the_check_of_the_pack_reports_the_problems_of_its_forms(self):
        from form_fixtures import FakeReach

        gates = {"smoker": ["a:machine"]}
        with mock.patch.object(check_pack.prices, "cheapest", return_value=()), \
                mock.patch.object(check_pack, "factory_demand", return_value=(None, {"x": 1})), \
                mock.patch.object(check_pack, "station_gates", return_value=gates), \
                mock.patch.object(check_pack, "station_problems", return_value=["a station"]) as stations, \
                mock.patch.object(check_pack, "form_problems", return_value=iter(["a form"])) as problems, \
                mock.patch.object(check_pack, "machine_gate_problems",
                                  return_value=iter(["a machine gate"])) as machine, \
                mock.patch.object(check_pack, "casing_line_problems",
                                  return_value=iter(["a casing line"])) as casings:
            found = check_pack.station_findings(mock.Mock(), FakeReach(), {"k"})
        self.assertEqual(found, (gates, ["a station", "a form", "a machine gate", "a casing line"]))
        self.assertEqual(stations.call_args.args[2], {"x": 1})
        self.assertEqual(problems.call_args.args[1:], ({"x": 1}, {"k"}))
        self.assertEqual(machine.call_args.args[1:], ({"x": 1}, {"k"}))
        self.assertEqual(casings.call_args.args[1:], ({"x": 1}, {*check_pack.MACHINES, *check_pack.REST}))

    def test_a_recipe_type_that_only_gives_chances_counts_what_the_factory_uses_up_of_it(self):
        # The marimorphosis has no price, so demand() holds no craft of it. Each stone in a hull is one (#31).
        flower = {"botania:marimorphosis"}
        reach = self.flower_reach(Slot(("t:forest", "t:plains"), 1, True))
        self.assertEqual(factory.chance_crafts(reach, flower, {"hull": 66}), 66)
        self.assertEqual(factory.chance_crafts(reach, flower, {}), 0)
        # A type with a price counts its own crafts, so nothing is added for it.
        self.assertEqual(factory.chance_crafts(reach, {"gtceu:assembler"}, {"hull": 66}), 0)

    def test_a_slot_that_plain_stone_also_fits_or_that_keeps_the_block_needs_no_flower(self):
        flower = {"botania:marimorphosis"}
        for stone in (Slot(("t:forest", "t:stone"), 1, True), Slot(("t:forest",), 1, False)):
            self.assertEqual(factory.chance_crafts(self.flower_reach(stone), flower, {"hull": 66}), 0)

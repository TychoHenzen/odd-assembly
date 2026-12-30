# ruff: noqa: F401,F811
from test_checks_shared import Slot, contextlib, factory, io, mock
from test_checks_shared import unittest
from test_checks_support_factorytest import FactoryTestFixture


class FactoryTestPart1(FactoryTestFixture, unittest.TestCase):
    def test_counts_through_a_chain_and_stops_at_a_loop(self):
        priced = [
            ("machine", 0, [Slot(["odd:part"], 4, True)], "a:machine", 1),
            ("part", 0, [Slot(["a:block"], 1, True)], "odd:part", 2),
            ("block", 0, [Slot(["a:ingot"], 9, True)], "a:block", 1),
            ("ingot", 0, [Slot(["a:block"], 1, True)], "a:ingot", 9),
        ]
        recipe = {key: name for name, _, _, key, _ in priced}
        items, crafts = factory.demand({"a:machine": 3}, dict.fromkeys(recipe, 1), recipe, priced)
        self.assertEqual((items["odd:part"], items["a:block"], crafts["part"]), (12, 12, 6))

    def test_factory_reports_whole_batches_for_output_demand(self):
        priced = [("odd:botania/doped_junction", 0, [Slot(["a:dust"], 1, True)], "odd:doped_junction", 4)]
        with (
            mock.patch.object(factory, "MACHINES", {}),
            mock.patch.object(factory, "REST", {"odd:doped_junction": 137, "gtceu:mv_buffer": 0}),
        ):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                factory.print_factory({"odd:doped_junction": 1}, {"odd:doped_junction": priced[0][0]}, priced)
        self.assertIn("odd:botania/doped_junction: 35 crafts for 137 odd:doped_junction", output.getvalue())

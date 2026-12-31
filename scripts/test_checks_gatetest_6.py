# ruff: noqa: F401,F811
from test_checks_shared import ENDLESS, Solver, gates, rule, stations, unittest
from test_checks_support_gatetest import GateTestFixture


class GateTestPart6(GateTestFixture, unittest.TestCase):
    def test_a_station_is_a_gate_when_its_recipes_hide_a_quest_item_and_the_factory_uses_it(self):
        rules = [
            rule("odd:smoking/part", ["a:dust", "minecraft:smoker"], "odd:part"),
            rule("odd:machine", ["odd:part"], "a:machine"),
        ]
        kinds = {"odd:smoking/part": "minecraft:smoking", "odd:machine": "minecraft:crafting_shaped"}
        start = dict.fromkeys(("a:dust", "minecraft:smoker"), ENDLESS)

        def without(drop):
            return Solver([entry for entry in rules if entry.name not in drop], start)

        gates = stations.station_gates(without, kinds, {"a:machine"})
        found = stations.station_problems(gates, kinds, {"odd:smoking/part": 10})
        # The three stations that this tiny pack does not use are tolls, and the smoker is a gate.
        self.assertEqual(len(found), 6)
        self.assertEqual([text for text in found if "smoker" in text], [])
        # The output names the quest item that the smoker gates, and no other station.
        self.assertEqual(
            stations.gate_lines(gates), ["smoker: a player loses 1 quest items without its recipes, such as a:machine"]
        )

    def test_a_station_with_a_way_around_it_or_a_few_crafts_is_a_toll(self):
        rules = [
            rule("odd:smoking/part", ["a:dust"], "odd:part"),
            rule("odd:machine", ["odd:part"], "a:machine"),
            rule("bypass", ["a:dust"], "a:machine"),
        ]
        kinds = {"odd:smoking/part": "minecraft:smoking"}

        def without(drop):
            return Solver([entry for entry in rules if entry.name not in drop], {"a:dust": ENDLESS})

        gates = stations.station_gates(without, kinds, {"a:machine"})
        found = stations.station_problems(gates, kinds, {"odd:smoking/part": 9})
        self.assertIn("without the recipes of the smoker, a player still reaches every quest item", found)
        self.assertIn("the MV factory takes 9 crafts of the pack's own recipes on the smoker, fewer than 10", found)

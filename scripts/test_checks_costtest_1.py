# ruff: noqa: F401,F811
from test_checks_shared import costs, exports, json, need, unittest


class CostTestPart1(unittest.TestCase):
    def test_takes_the_cheapest_recipe(self):
        priced = [
            ("dear", 0, [need("a:ore", amount=3)], "a:plate", 1),
            ("cheap", 0.5, [need("a:ore", amount=2)], "a:plate", 2),
        ]
        self.assertEqual(costs.costs({"a:ore": 1}, priced)[0]["a:plate"], 1.25)

    def test_an_item_without_a_raw_value_has_no_cost(self):
        self.assertNotIn("a:plate", costs.costs({}, [("press", 0, [need("a:ore", amount=1)], "a:plate", 1)])[0])

    def test_a_recipe_that_makes_its_own_input_is_an_error(self):
        priced = [
            ("copy", 0, [need("a:gem", amount=1)], "a:gem2", 2),
            ("back", 0, [need("a:gem2", amount=1)], "a:gem", 1),
            ("dig", 0, [need("a:ore", amount=1)], "a:gem", 1),
        ]
        with self.assertRaisesRegex(ValueError, "a:gem"):
            costs.costs({"a:ore": 1}, priced)

    def test_exports_and_prices_do_not_depend_on_the_order_of_a_boot(self):
        boots = [[{"id": "b", "n": 1}, {"id": "a", "n": 2}], [{"n": 2, "id": "a"}, {"n": 1, "id": "b"}]]
        self.assertEqual(*(json.dumps(exports.in_order(boot)) for boot in boots))
        # The two differ by less than 0.1%, so the first one wins.
        ore = [need("a:ore", amount=1)]
        priced = [("b", 0, ore, "a:part", 1), ("a", 0.0001, ore, "a:part", 1)]
        self.assertEqual(costs.costs({"a:ore": 1}, priced), costs.costs({"a:ore": 1}, priced[::-1]))

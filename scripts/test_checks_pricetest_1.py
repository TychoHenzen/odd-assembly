# ruff: noqa: F401,F811
import os

import prices
from test_checks_shared import COINS, HERE, Prices, mock, types, unittest
from test_checks_support_pricetest import PriceTestFixture


class PriceTestPart1(PriceTestFixture, unittest.TestCase):
    def test_a_price_is_one_and_a_half_times_the_value_rounded_up(self):
        self.assertEqual(self.prices.price("a:gem", 1), [("a:middle", 1), ("a:small", 1)])
        self.assertEqual(self.prices.price("a:hull", 1), [("a:big", 1), ("a:middle", 6)])

    def test_a_reward_is_a_quarter_of_the_value_rounded_down(self):
        self.assertEqual(self.prices.reward([("a:gem", 5)]), [("a:small", 8)])
        self.assertEqual(self.prices.reward([("a:gem", 1)]), [("a:small", 1)])

    def test_a_price_and_a_reward_stay_below_the_top_coin(self):
        # A player who has not reached the tier of a coin holds none of it.
        self.assertEqual(self.prices.price("a:hull", 1, top="a:middle"), [("a:middle", 15), ("a:small", 2)])
        self.assertEqual(self.prices.reward([("a:hull", 10)], top="a:middle"), [("a:middle", 25), ("a:small", 2)])
        self.assertEqual(self.prices.reward([("a:hull", 10)]), [("a:big", 2), ("a:middle", 5)])

    def test_reports_a_coin_that_costs_too_much_to_mint(self):
        self.assertEqual(list(self.prices.problems()), [])
        dear = Prices({"a:small": 1, "a:middle": 12}, COINS)
        self.assertIn("a:middle", next(dear.problems()))

    def test_a_price_covers_the_cheapest_way_to_mint_it(self):
        # The middle coin is cheap here, so a player would pay with that one.
        cheap = Prices({"a:small": 1, "a:middle": 9, "a:gem": 60}, COINS)
        paid = sum(dict(COINS)[coin] * count for coin, count in cheap.price("a:gem", 1))
        self.assertGreaterEqual(paid / 10 * 9, 60 * 1.5)

    def test_item_costs_include_ev_and_keep_earlier_tier_costs(self):
        exports = types.SimpleNamespace(load_recipes=lambda: None)
        tiers = [
            ({"ev_only": 30, "shared": 30}, {}),
            ({"hv_only": 20, "shared": 20}, {}),
            ({"mv_only": 10, "shared": 10}, {}),
        ]
        with mock.patch("prices.Reach", return_value=object()), mock.patch(
            "prices.cheapest", side_effect=tiers
        ) as cheapest:
            found = prices.item_costs(exports)

        self.assertEqual(found, {"ev_only": 30, "hv_only": 20, "mv_only": 10, "shared": 10})
        self.assertEqual(
            [call.args[2:] for call in cheapest.call_args_list],
            [(prices.TOO_LATE_EV,), (prices.TOO_LATE_HV,), ()],
        )

    def test_ev_prices_stop_at_the_titanium_coin(self):
        root = os.path.dirname(HERE)
        chain = prices.coin_chain(root, "odd:titanium_coin")
        self.assertEqual(chain[-1], ("odd:titanium_coin", 10000))
        self.assertNotIn(("odd:tungsten_steel_coin", 100000), chain)

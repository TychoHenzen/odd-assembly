# ruff: noqa: F401,F811
from test_checks_shared import COINS, Prices, unittest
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

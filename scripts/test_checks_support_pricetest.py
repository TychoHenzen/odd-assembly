# ruff: noqa: F401,F811
from test_checks_shared import COINS, Prices


class PriceTestFixture:
    def setUp(self):
        self.prices = Prices({"a:small": 1, "a:middle": 10, "a:big": 100, "a:gem": 7, "a:hull": 101}, COINS)

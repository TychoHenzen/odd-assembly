"""Turns item values into coins: shop prices and quest rewards."""
import json
import os

import values
from checks import costs, world
from checks.reach import Reach
from checks.solver import Solver

COIN_LIST = os.path.join("config", "lightmanscurrency", "MasterCoinList.json")
# Buying costs more than making, so the shop never replaces production.
MARKUP = 1.5
# The share of a quest's cost that its reward pays back.
REWARD_SHARE = 0.25
# Minting a coin may cost at most this much more than the cheapest way to the same money.
MINT_SPREAD = 1.15
# Milestone 1 ends at MV, so nothing that needs HV power may set a price.
TOO_LATE = ["@power:3"]


def cheapest(exports, reach):
    """Returns ({item: cost of one}, {item: name of its cheapest recipe}, the priced recipes)
    for all that milestone 1 can make."""
    solver = Solver(reach.rules, world.START, TOO_LATE, unlikely=world.NEVER_FOUND.fullmatch)
    priced = list(costs.priced_rules(reach.rules, exports.recipes, reach.read, solver.reaches))
    return (*costs.costs(values.RAW, priced), priced)


def item_costs(exports):
    """Returns {item: cost of one in raw materials} for all that milestone 1 can make."""
    exports.load_recipes()
    return cheapest(exports, Reach(exports))[0]


def coin_chain(root):
    """Returns [(coin, worth in the smallest coin)] from the list that Lightman's Currency reads."""
    with open(os.path.join(root, COIN_LIST), encoding="utf-8") as file:
        chain = json.load(file)["Chains"][0]["CoreChain"]
    coins, worth = [], 1
    for entry in chain:
        worth *= entry.get("exchangeRate", 1)
        coins.append((entry["Coin"], worth))
    return coins


class Prices:
    def __init__(self, cost, coins):
        self.cost = cost
        # Money is only worth what the cheapest way to mint it costs, because an ATM changes
        # every coin into the others. Coins of later tiers have no cost yet.
        self.coins = [(coin, worth) for coin, worth in coins if coin in cost]
        self.unit = min(cost[coin] / worth for coin, worth in self.coins)

    def problems(self):
        for coin, worth in self.coins:
            spread = self.cost[coin] / worth / self.unit
            if spread > MINT_SPREAD:
                yield (f"minting {coin} costs {spread:.2f} times what the same money costs in the cheapest coin. "
                       "Change its recipe in kubejs/server_scripts/coins.js")

    def value(self, stacks):
        """The cost of [(item, count)] in raw materials."""
        return sum(self.cost[item] * count for item, count in stacks)

    def price(self, item, count):
        return self._coins(self.value([(item, count)]) * MARKUP, up=True)

    def reward(self, stacks):
        return self._coins(self.value(stacks) * REWARD_SHARE, up=False)

    def _coins(self, value, up):
        """At least one coin, in at most two kinds of coins so that a price is easy to pay."""
        amount = max(value / self.unit, 1)
        fitting = [index for index, (_, worth) in enumerate(self.coins) if worth <= amount]
        smallest = self.coins[max(fitting[-1] - 1, 0)][1]
        # The small difference keeps a price of exactly 3 coins from becoming 4.
        amount = int(-(-(amount - 1e-9) // smallest) if up else (amount + 1e-9) // smallest) * smallest
        stacks = []
        for coin, worth in reversed(self.coins):
            if amount >= worth:
                stacks.append((coin, int(amount // worth)))
                amount %= worth
        return stacks

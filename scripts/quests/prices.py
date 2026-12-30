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
# Nothing that needs HV power may set the price of what a player can make at MV, because a
# recipe of a later tier must never change what an MV shop or an MV quest pays.
TOO_LATE = ["@power:3"]
# Items that only EV can make get their price from recipes up to EV power.
TOO_LATE_EV = ["@power:5"]
# Items that only HV can make get their price from recipes up to HV power.
TOO_LATE_HV = ["@power:4"]


def cheapest(exports, reach, banned=TOO_LATE):
    """Returns ({item: cost of one}, {item: name of its cheapest recipe}, the priced recipes)
    for all that a player can make without the power tiers in banned."""
    solver = Solver(reach.rules, world.START, banned, unlikely=world.NEVER_FOUND.fullmatch)
    priced = list(costs.priced_rules(reach.rules, exports.recipes, reach.read, solver.reaches))
    return (*costs.costs(values.RAW, priced), priced)


def item_costs(exports):
    """Returns {item: cost of one} up to EV, keeping the cost from the earliest tier."""
    exports.load_recipes()
    reach = Reach(exports)
    return {
        **cheapest(exports, reach, TOO_LATE_EV)[0],
        **cheapest(exports, reach, TOO_LATE_HV)[0],
        **cheapest(exports, reach)[0],
    }


def coin_chain(root, through=None):
    """Returns [(coin, worth in the smallest coin)] from the list that Lightman's Currency reads."""
    with open(os.path.join(root, COIN_LIST), encoding="utf-8") as file:
        chain = json.load(file)["Chains"][0]["CoreChain"]
    coins, worth = [], 1
    for entry in chain:
        worth *= entry.get("exchangeRate", 1)
        coins.append((entry["Coin"], worth))
    if through is not None:
        coins = coins[:[coin for coin, _ in coins].index(through) + 1]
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

    def price(self, item, count, top=None):
        """The coins for count of item, none of them above the coin top, or any coin when top
        is None. A player holds no coin of a tier that they have not reached yet."""
        return self._coins(self.value([(item, count)]) * MARKUP, True, top)

    def reward(self, stacks, top=None):
        return self._coins(self.value(stacks) * REWARD_SHARE, False, top)

    def _coins(self, value, up, top):
        """At least one coin, in at most two kinds of coins so that a price is easy to pay."""
        coins = self.coins if top is None else self.coins[:[coin for coin, _ in self.coins].index(top) + 1]
        amount = max(value / self.unit, 1)
        fitting = [index for index, (_, worth) in enumerate(coins) if worth <= amount]
        smallest = coins[max(fitting[-1] - 1, 0)][1]
        # The small difference keeps a price of exactly 3 coins from becoming 4.
        amount = int(-(-(amount - 1e-9) // smallest) if up else (amount + 1e-9) // smallest) * smallest
        stacks = []
        for coin, worth in reversed(coins):
            if amount >= worth:
                stacks.append((coin, int(amount // worth)))
                amount %= worth
        return stacks

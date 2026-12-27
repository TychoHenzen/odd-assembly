# ruff: noqa: F401,F811
from test_checks_shared import COINS, LATER_TIERS, Prices, SOLD_BEFORE, layout, reward, shop, unittest
from test_checks_support_shoptest import ShopTestFixture


class ShopTestPart3(ShopTestFixture, unittest.TestCase):
    def test_no_page_sells_what_a_quest_of_a_later_tier_unlocks(self):
        modules, stalls, _ = self.real_shop()
        quests = {(chapter, entry["key"]): entry for chapter, module in modules.items() for entry in module.QUESTS}
        for page, later in LATER_TIERS.items():
            for buy in self.buys(stalls[page]).values():
                self.assertFalse(self.chapters_needed(quests, page, buy) & later, f"{page} sells {buy['key']}")

    def test_every_item_sold_before_stays_on_its_page_under_its_key(self):
        _, stalls, _ = self.real_shop()
        for page, items in SOLD_BEFORE.items():
            keys = {"buy_" + name.replace(":", "_") for name in items}
            self.assertLessEqual(keys, set(self.buys(stalls[f"shop_{page}"])), page)

    def test_every_buy_quest_opens_after_the_first_quest_that_asks_for_its_item_and_the_layout_holds(self):
        modules, stalls, _ = self.real_shop()
        first = shop.first_quests(modules)
        for key, stall in stalls.items():
            for entry in self.buys(stall).values():
                self.assertEqual(entry["after"], ["/".join(first[entry["rewards"][0]["item"]])], entry["key"])
        self.assertEqual(list(layout.layout_problems(modules | stalls)), [])

    def test_only_quests_with_items_pay_coins(self):
        self.assertEqual(shop.add_rewards(self.modules, self.prices), [])
        self.assertEqual(
            [[reward["count"] for reward in entry["rewards"]] for entry in self.modules["one"].QUESTS], [[7], [1], []]
        )

    def test_a_chapter_pays_no_coin_above_its_own_top_coin(self):
        rich = Prices({"a:small": 1, "a:middle": 10, "a:big": 100, "a:gem": 700}, COINS)
        self.assertEqual(shop.add_rewards(self.modules, rich), [])
        early = self.modules["one"].QUESTS[1]
        self.assertEqual(early["rewards"], [reward("a:small", 175, team=True)])
        early["rewards"] = []
        self.modules["one"].COIN = "a:big"
        shop.add_rewards(self.modules, rich)
        self.assertEqual(early["rewards"], [reward("a:big", 1, team=True), reward("a:middle", 7, team=True)])

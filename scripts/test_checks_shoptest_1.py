# ruff: noqa: F401,F811
from test_checks_shared import shop, unittest
from test_checks_support_shoptest import ShopTestFixture


class ShopTestPart1(ShopTestFixture, unittest.TestCase):
    def test_a_buy_quest_opens_after_the_first_quest_with_the_item(self):
        chapters, problems = self.build("a:gem")
        buy = chapters["shop_lv"].QUESTS[1]
        self.assertEqual(problems, [])
        self.assertEqual(buy["after"], ["one/early"])
        self.assertTrue(buy["repeat"] and chapters["shop_lv"].LINEAR and buy["tasks"][0]["consume"])

    def test_refuses_to_sell_what_no_quest_asks_for(self):
        self.assertIn("no quest asks for it", self.build("a:hull")[1][0])

    def test_the_steam_page_sells_sticky_resin_after_rubber(self):
        modules, stalls, problems = self.real_shop()
        buy = self.buys(stalls["shop_steam"])["buy_gtceu_sticky_resin"]
        rubber = {entry["key"]: entry for entry in modules["steam"].QUESTS}["rubber"]
        self.assertEqual((problems, buy["after"], buy["repeat"]), ([], ["steam/rubber"], True))
        self.assertIn("gtceu:sticky_resin", [task["item"] for task in rubber["tasks"]])
        self.assertEqual(buy["rewards"][0]["item"], "gtceu:sticky_resin")

    def test_the_mv_page_sells_the_emitter_and_the_sensor_after_their_quests(self):
        _, stalls, problems = self.real_shop()
        buys = self.buys(stalls["shop_mv"])
        self.assertEqual(problems, [])
        self.assertEqual(buys["buy_gtceu_mv_emitter"]["after"], ["mv/mv_emitter"])
        self.assertEqual(buys["buy_gtceu_mv_sensor"]["after"], ["mv/mv_sensor"])

    def test_the_generator_asks_for_a_part_that_no_shop_sells(self):
        modules, _, _ = self.real_shop()
        self.assertEqual(shop.unsold_problems(modules), [])
        shop.SHOP = [
            (
                key,
                title,
                icon,
                {group: [row for row in rows if row[0] != "gtceu:mv_emitter"] for group, rows in groups.items()},
            )
            for key, title, icon, groups in shop.SHOP
        ]
        problems = shop.unsold_problems(modules)
        self.assertEqual(len(problems), 1)
        self.assertIn('mv/mv_emitter ("MV Emitter")', problems[0])
        self.assertIn("gtceu:mv_emitter", problems[0])

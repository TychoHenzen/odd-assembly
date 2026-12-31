# ruff: noqa: F401,F811
from test_checks_shared import goods, shop, unittest
from test_checks_support_shoptest import ShopTestFixture


class ShopTestPart2(ShopTestFixture, unittest.TestCase):
    def test_the_generator_accepts_a_handy_block_that_no_shop_sells(self):
        modules, _, _ = self.real_shop()
        asked, sold = self.asked(modules), shop.sold_items()
        for name in ("create:mechanical_mixer", "create:basin", "gtceu:mv_machine_hull", "gtceu:lv_assembler"):
            self.assertIn(name, asked)
            self.assertNotIn(name, sold)
            self.assertFalse(goods.is_good(name), name)
        self.assertEqual(shop.unsold_problems(modules), [])

    def test_the_generator_accepts_what_a_reason_keeps_out(self):
        modules, _, _ = self.real_shop()
        asked = self.asked(modules)
        for name in ("odd:steel_coin", "gtceu:hot_kanthal_ingot", "gtceu:diode"):
            self.assertIn(name, asked)
            self.assertTrue(goods.is_good(name), name)
            self.assertTrue(goods.reason_to_keep_out(name), name)

    def test_each_page_has_a_heading_for_each_section(self):
        _, stalls, _ = self.real_shop()
        for key, stall in stalls.items():
            headings = [entry for entry in stall.QUESTS if not entry["key"].startswith("buy_")]
            self.assertEqual(len(headings), 3, key)

    def test_no_heading_shows_the_icon_of_a_buy_quest_on_its_page(self):
        _, stalls, problems = self.real_shop()
        self.assertEqual(problems, [])
        for key, stall in stalls.items():
            headings = {entry["icon"] for entry in stall.QUESTS if not entry["key"].startswith("buy_")}
            self.assertFalse(headings & {entry["icon"] for entry in self.buys(stall).values()}, key)

    def test_the_generator_refuses_a_heading_icon_that_the_page_sells(self):
        self.addCleanup(setattr, shop, "HEADING_ICONS", shop.HEADING_ICONS)
        shop.HEADING_ICONS = dict(shop.HEADING_ICONS, **{"Raw Materials": "a:gem"})
        self.assertIn("the heading Raw Materials shows a:gem", self.build("a:gem")[1][0])

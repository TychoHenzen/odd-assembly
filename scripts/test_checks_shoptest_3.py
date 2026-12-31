# ruff: noqa: F401,F811
from test_checks_shared import COINS, HERE, LATER_TIERS, Prices, SOLD_BEFORE, goods, layout, os, reward, shop, unittest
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

    def test_ev_route_waits_for_hv_and_orders_the_void_miner_after_its_machines(self):
        modules, _, problems = self.real_shop()
        ev = {entry["key"]: entry for entry in modules["ev"].QUESTS}
        self.assertEqual(problems, [])
        self.assertEqual(modules["ev"].COIN, "odd:titanium_coin")
        self.assertEqual(ev["ev_hull"]["after"], [
            "hv/ore_factory", "hv/hv_field_generator", "hv/hv_emitter", "hv/stainless_coin", "ev_casing"])
        self.assertEqual(ev["ev_motor"]["after"], ["ev_hull"])
        self.assertEqual(ev["void_miner"]["after"], ["ev_hull", "ev_motor"])
        self.assertEqual(ev["platinum_group_sludge"]["after"], ["void_miner"])

    def test_void_miner_produces_the_ev_materials_and_sludge_without_veins(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "server_scripts", "void_miner.js"), encoding="utf-8") as file:
            recipes = file.read()
        with open(os.path.join(root, "kubejs", "startup_scripts", "void_miner.js"), encoding="utf-8") as file:
            machine = file.read()
        for material in ("raw_tungstate", "platinum_group_sludge_dust", "raw_platinum", "iridium_dust", "osmium_dust"):
            self.assertIn(f"gtceu:{material}", recipes)
        self.assertIn("event.recipes.gtceu.chemical_reactor('odd:recover_platinum')", recipes)
        self.assertIn("inputFluids('#forge:sulfuric_acid 1000')", recipes)
        self.assertIn("event.create('void_miner', 'multiblock')", machine)
        self.assertIn(".setMaxIOSize(0, 4, 0, 0)", machine)
        self.assertIn("FactoryBlockPattern.start()", machine)

    def test_ev_shop_uses_titanium_and_only_sells_after_first_production(self):
        modules, stalls, problems = self.real_shop()
        ev_buys = self.buys(stalls["shop_ev"])
        self.assertEqual(problems, [])
        self.assertEqual(stalls["shop_ev"].QUESTS[0]["icon"], "minecraft:iron_pickaxe")
        expected_first_quest = {
            "gtceu:raw_tungstate": "ev/void_miner",
            "gtceu:iridium_dust": "ev/platinum_group_sludge",
            "gtceu:osmium_dust": "ev/platinum_group_sludge",
        }
        for sold, first_quest in expected_first_quest.items():
            buy = ev_buys["buy_" + sold.replace(":", "_")]
            self.assertEqual(buy["after"], [first_quest])
            self.assertEqual(buy["tasks"][0]["item"], "odd:titanium_coin")
        self.assertNotIn("gtceu:ev_machine_hull", shop.sold_items())
        self.assertNotIn("gtceu:ev_electric_motor", shop.sold_items())
        self.assertIsNotNone(goods.reason_to_keep_out("gtceu:ev_electric_motor"))

    def test_ev_chapter_layout_has_no_overlapping_icons_or_crossing_lines(self):
        modules, _, _ = self.real_shop()
        chapter = modules["ev"]
        self.assertEqual(list(layout.layout_problems({"ev": chapter})), [])
        lines = layout.same_chapter_lines("ev", chapter)
        self.assertEqual(len(lines), 16)
        self.assertTrue(all(shown for _, _, shown in lines))
        self.assertEqual([entry["key"] for entry in chapter.QUESTS if entry["hide_lines"]], [])
        self.assertLessEqual(max(entry["x"] for entry in chapter.QUESTS) - min(entry["x"] for entry in chapter.QUESTS), 14)

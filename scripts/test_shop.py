"""Tests for the shop pages: what they sell, where, and what the generator refuses.

test_checks.py imports ShopTest, so `python scripts/test_checks.py` runs these too.
"""
import importlib
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

import chapters as book  # noqa: E402
import goods  # noqa: E402
import layout  # noqa: E402
import shop  # noqa: E402
from prices import Prices  # noqa: E402
from quest_data import check, item, quest, reward  # noqa: E402
from test_hv import COIN_CHAIN  # noqa: E402

COINS = [("a:small", 1), ("a:middle", 10), ("a:big", 100)]
# What the four shop pages sold before the pages of #21 were completed, from the shop.py of that time.
SOLD_BEFORE = {
    "steam": """
        exnihilosequentia:iron_pieces exnihilosequentia:copper_pieces exnihilosequentia:tin_pieces
        exnihilosequentia:lead_pieces exnihilosequentia:nickel_pieces exnihilosequentia:gold_pieces
        exnihilosequentia:silver_pieces minecraft:redstone gtceu:raw_sulfur exnihilosequentia:crushed_andesite
        exnihilosequentia:crushed_diorite exnihilosequentia:crushed_granite allthecompressed:gravel_1x
        minecraft:oak_log gtceu:bronze_ingot gtceu:steel_ingot gtceu:rubber_plate create:andesite_alloy
        create:brass_casing create:mechanical_crafter create:mechanical_press create:deployer
        exnihilosequentia:iron_mesh exnihilosequentia:diamond_mesh functionalstorage:oak_1
        functionalstorage:copper_upgrade functionalstorage:gold_upgrade functionalstorage:diamond_upgrade
        toms_storage:ts.storage_terminal toms_storage:ts.inventory_connector create:item_vault treetap:tap""",
    "lv": """
        gtceu:raw_aluminium gtceu:raw_realgar gtceu:raw_sphalerite gtceu:tin_single_cable
        gtceu:basic_electronic_circuit gtceu:lv_electric_motor gtceu:powderbarrel toms_storage:ts.crafting_terminal
        functionalstorage:storage_controller createaddition:electric_motor computercraft:turtle_normal
        computercraft:turtle_advanced advancedperipherals:chunk_controller extendedcrafting:basic_auto_table""",
    "mv": """
        gtceu:raw_cobaltite gtceu:raw_vanadium_magnetite gtceu:raw_platinum gtceu:certus_quartz_gem ae2:sky_dust
        gtceu:aluminium_ingot gtceu:good_electronic_circuit gtceu:basic_integrated_circuit gtceu:mv_electric_motor
        ae2:logic_processor ae2:engineering_processor ae2:calculation_processor functionalstorage:netherite_upgrade
        toms_storage:ts.adv_wireless_terminal extendedcrafting:advanced_auto_table ae2:item_storage_cell_1k
        ae2:item_storage_cell_4k ae2:blank_pattern ae2:crafting_accelerator merequester:requester
        ae2netanalyser:network_analyser""",
    "hv": """
        gtceu:stainless_steel_ingot gtceu:hv_electric_motor ae2:item_storage_cell_16k
        expatternprovider:ex_pattern_provider""",
}
SOLD_BEFORE = {page: set(text.split()) for page, text in SOLD_BEFORE.items()}


# The chapters of the tiers after each page's own tier.
LATER_TIERS = {"shop_steam": {"lv", "mv", "hv"}, "shop_lv": {"mv", "hv"}, "shop_mv": {"hv"}}


def needed(quests, where):
    """Returns (chapter, key) of every quest that the quest `where` needs, directly or not."""
    direct = {layout.chapter_and_name(where[0], name) for name in quests[where]["after"]}
    return direct.union(*(needed(quests, before) for before in direct))


class ShopTest(unittest.TestCase):
    def setUp(self):
        self.modules = {"one": types.SimpleNamespace(QUESTS=[
            quest("late", "Late", 0, 0, item("a:gem", 4), after=["early"]),
            quest("early", "Early", 0, 0, item("a:gem")),
            quest("read", "Read", 0, 0, check()),
        ])}
        self.prices = Prices({"a:small": 1, "a:gem": 7}, COINS)
        self.addCleanup(setattr, shop, "SHOP", shop.SHOP)
        self.addCleanup(setattr, shop, "MV_COIN", shop.MV_COIN)
        shop.MV_COIN = "a:small"

    def build(self, sold):
        shop.SHOP = [("lv", "Shop", "a:small", {"Raw Materials": [(sold, 2, "Gems")]})]
        return shop.build(self.modules, self.prices)

    def test_a_buy_quest_opens_after_the_first_quest_with_the_item(self):
        chapters, problems = self.build("a:gem")
        buy = chapters["shop_lv"].QUESTS[1]
        self.assertEqual(problems, [])
        self.assertEqual(buy["after"], ["one/early"])
        self.assertTrue(buy["repeat"] and chapters["shop_lv"].LINEAR and buy["tasks"][0]["consume"])

    def test_refuses_to_sell_what_no_quest_asks_for(self):
        self.assertIn("no quest asks for it", self.build("a:hull")[1][0])

    def real_shop(self):
        """Builds the shop of the pack out of its real chapters, with every item priced at 900. Returns the
        chapters, the shop pages and the problems of the build."""
        shop.MV_COIN = "odd:aluminium_coin"
        modules = {key: importlib.import_module(f"chapters.{key}") for key in book.CHAPTERS}
        sold = [name for _, _, _, groups in shop.SHOP for entries in groups.values() for name, _, _ in entries]
        stalls, problems = shop.build(modules, Prices(dict(COIN_CHAIN) | dict.fromkeys(sold, 900), COIN_CHAIN))
        return modules, stalls, problems

    def buys(self, stall):
        return {entry["tasks"] and entry["key"]: entry for entry in stall.QUESTS if entry["key"].startswith("buy_")}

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
        shop.SHOP = [(key, title, icon, {group: [row for row in rows if row[0] != "gtceu:mv_emitter"]
                                         for group, rows in groups.items()}) for key, title, icon, groups in shop.SHOP]
        problems = shop.unsold_problems(modules)
        self.assertEqual(len(problems), 1)
        self.assertIn('mv/mv_emitter ("MV Emitter")', problems[0])
        self.assertIn("gtceu:mv_emitter", problems[0])

    def asked(self, modules):
        return {task["item"] for module in modules.values() for entry in module.QUESTS for task in entry["tasks"]
                if task["type"] == "item"}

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
            self.assertEqual(len(headings), 2 + (key != "shop_hv"), key)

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

    def test_no_page_sells_what_a_quest_of_a_later_tier_unlocks(self):
        modules, stalls, _ = self.real_shop()
        quests = {(chapter, entry["key"]): entry for chapter, module in modules.items() for entry in module.QUESTS}
        for page, later in LATER_TIERS.items():
            for buy in self.buys(stalls[page]).values():
                first = layout.chapter_and_name(page, buy["after"][0])
                reached = {chapter for chapter, _ in needed(quests, first) | {first}}
                self.assertFalse(reached & later, f"{page} sells {buy['key']}, which needs {reached & later}")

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
        self.assertEqual([[reward["count"] for reward in entry["rewards"]] for entry in self.modules["one"].QUESTS],
                         [[7], [1], []])

    def test_a_chapter_pays_no_coin_above_its_own_top_coin(self):
        rich = Prices({"a:small": 1, "a:middle": 10, "a:big": 100, "a:gem": 700}, COINS)
        self.assertEqual(shop.add_rewards(self.modules, rich), [])
        early = self.modules["one"].QUESTS[1]
        self.assertEqual(early["rewards"], [reward("a:small", 175, team=True)])
        early["rewards"] = []
        self.modules["one"].COIN = "a:big"
        shop.add_rewards(self.modules, rich)
        self.assertEqual(early["rewards"], [reward("a:big", 1, team=True), reward("a:middle", 7, team=True)])

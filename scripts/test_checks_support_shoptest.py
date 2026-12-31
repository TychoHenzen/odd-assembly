# ruff: noqa: F401,F811
from test_checks_shared import COINS, COIN_CHAIN, Prices, book, check, importlib, item, layout, needed, quest, shop
from test_checks_shared import types


class ShopTestFixture:
    def setUp(self):
        self.modules = {
            "one": types.SimpleNamespace(
                QUESTS=[
                    quest("late", "Late", 0, 0, item("a:gem", 4), after=["early"]),
                    quest("early", "Early", 0, 0, item("a:gem")),
                    quest("read", "Read", 0, 0, check()),
                ]
            )
        }
        self.prices = Prices({"a:small": 1, "a:gem": 7}, COINS)
        self.addCleanup(setattr, shop, "SHOP", shop.SHOP)
        self.addCleanup(setattr, shop, "MV_COIN", shop.MV_COIN)
        shop.MV_COIN = "a:small"

    def build(self, sold):
        shop.SHOP = [("lv", "Shop", "a:small", {"Raw Materials": [(sold, 2, "Gems")]})]
        return shop.build(self.modules, self.prices)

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

    def asked(self, modules):
        return {
            task["item"]
            for module in modules.values()
            for entry in module.QUESTS
            for task in entry["tasks"]
            if task["type"] == "item"
        }

    def chapters_needed(self, quests, page, buy):
        """Returns the chapter of the first quest that a buy quest opens after, and of every quest before it."""
        first = layout.chapter_and_name(page, buy["after"][0])
        return {chapter for chapter, _ in needed(quests, first) | {first}}

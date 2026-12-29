# ruff: noqa: F401,F811
from test_checks_shared import HERE, Prices, check, command, contextlib, fake_exports, fluid, gen_quests, io, item
from test_checks_shared import os, quest, reward, shop, shutil, snbt, tempfile, types
from test_checks_generator_chapters import first_chapter, second_chapter


class GeneratorTestFixture:
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.saved = gen_quests.book, gen_quests.load_exports, gen_quests.importlib, gen_quests.prices, shop.SHOP
        self.coin, self.icons = shop.MV_COIN, shop.HEADING_ICONS
        shop.HEADING_ICONS = {"Raw Materials": "a:hammer"}
        self.modules = {"one": first_chapter(), "two": second_chapter()}
        gen_quests.book = types.SimpleNamespace(
            GROUPS=[("first", "First"), ("second", "Second"), ("shop", "Shop")],
            CHAPTERS=["one", "two"],
            BOOK_ICON="a:dirt",
            BOOK="{ }\n",
        )
        gen_quests.load_exports = lambda root: fake_exports()
        gen_quests.prices = types.SimpleNamespace(
            Prices=Prices,
            item_costs=lambda exports: {"a:stone": 1, "a:dirt": 2},
            coin_chain=lambda root: [("a:stone", 1)],
        )
        shop.SHOP = [("lv", "Shop", "a:stone", {"Raw Materials": [("a:dirt", 4, "Dirt")]})]
        shop.MV_COIN = "a:stone"
        gen_quests.importlib = types.SimpleNamespace(import_module=lambda name: self.modules[name.split(".")[1]])
        self.addCleanup(self.restore)

    def restore(self):
        gen_quests.book, gen_quests.load_exports, gen_quests.importlib, gen_quests.prices, shop.SHOP = self.saved
        shop.MV_COIN, shop.HEADING_ICONS = self.coin, self.icons

    def run_generator(self):
        real = os.listdir
        os.listdir = lambda path: ["one.py", "two.py"] if path.startswith(HERE) else real(path)
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output):
                code = gen_quests.main(self.root)
        finally:
            os.listdir = real
        return code, output.getvalue()

    def read(self, name):
        with open(os.path.join(self.root, "config", "ftbquests", "quests", name)) as file:
            return snbt.parse(file.read())

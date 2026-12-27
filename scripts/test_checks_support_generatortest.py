# ruff: noqa: F401,F811
from test_checks_shared import HERE, Prices, check, command, contextlib, fake_exports, fluid, gen_quests, io, item
from test_checks_shared import os, quest, reward, shop, shutil, snbt, tempfile, types


class GeneratorTestFixture:
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.saved = gen_quests.book, gen_quests.load_exports, gen_quests.importlib, gen_quests.prices, shop.SHOP
        self.coin, self.icons = shop.MV_COIN, shop.HEADING_ICONS
        shop.HEADING_ICONS = {"Raw Materials": "a:hammer"}
        self.modules = {
            "one": types.SimpleNamespace(
                TITLE="One",
                ICON="a:dirt",
                GROUP="first",
                QUESTS=[
                    quest(
                        "start",
                        "Start",
                        0,
                        0,
                        [item("a:dirt", 8, consume=True), fluid("a:water", 500), check()],
                        rewards=[reward("a:stone", 2), command("/say hi {p}")],
                        repeat=True,
                        cooldown=60,
                        choice=[reward("a:stone", 3), reward("a:dirt")],
                    ),
                    quest("other", "Other", 2, 0, check(), text="T"),
                ],
            ),
            "two": types.SimpleNamespace(
                TITLE="Two",
                ICON="a:dirt",
                GROUP="second",
                QUESTS=[
                    quest(
                        "next",
                        'The "next" one',
                        1,
                        0.5,
                        check(),
                        after=["one/start"],
                        icon="a:hammer",
                        hidden=True,
                        text="T",
                    ),
                    quest(
                        "either",
                        "Either",
                        3,
                        0,
                        check(),
                        text="T",
                        after=["one/start", "one/other"],
                        any_of=True,
                        subtitle="Sub",
                        shape="gear",
                        size=2,
                        optional=True,
                    ),
                ],
            ),
        }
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

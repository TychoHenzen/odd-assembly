# ruff: noqa: F401,F811
from test_checks_shared import fake_exports, gen_quests, item, os, quest, shop, types, unittest
from test_checks_support_generatortest import GeneratorTestFixture


class GeneratorTestPart1(GeneratorTestFixture, unittest.TestCase):
    def test_writes_every_feature(self):
        self.assertEqual(self.run_generator()[0], 0)
        first = self.read("chapters/one.snbt")["quests"][0]
        self.assertEqual([task["type"] for task in first["tasks"]], ["item", "fluid", "checkmark"])
        self.assertEqual((first["tasks"][0]["count"], first["tasks"][0]["consume_items"]), (8, True))
        self.assertEqual(first["tasks"][0]["id"], gen_quests.qid("one", "start", "task"))
        self.assertEqual(first["tasks"][1]["amount"], 500)
        self.assertEqual(first["rewards"][0]["count"], 2)
        self.assertEqual((first["rewards"][1]["command"], first["rewards"][1]["elevate_perms"]), ("/say hi {p}", True))
        self.assertEqual((first["can_repeat"], first["repeat_cooldown"]), (True, 60))
        second = self.read("chapters/two.snbt")
        self.assertEqual(second["quests"][0]["dependencies"], [first["id"]])
        self.assertEqual((second["quests"][0]["icon"], second["quests"][0]["title"]), ("a:hammer", 'The "next" one'))
        self.assertTrue(second["quests"][0]["hide_until_deps_complete"])
        groups = self.read("chapter_groups.snbt")["chapter_groups"]
        self.assertEqual(second["group"], groups[1]["id"])
        stall = self.read("chapters/shop_lv.snbt")
        buy = stall["quests"][1]
        self.assertEqual((stall["progression_mode"], buy["dependencies"]), ("linear", [first["id"]]))
        self.assertEqual((buy["rewards"][0]["team_reward"], buy["tasks"][0]["consume_items"]), (True, True))

    def test_writes_nothing_for_a_part_that_no_shop_sells(self):
        self.modules["one"].QUESTS.append(quest("emitter", "MV Emitter", 4, 0, item("gtceu:mv_emitter"), text="T"))
        gen_quests.load_exports = lambda root: types.SimpleNamespace(
            **dict(vars(fake_exports()), items={"a:dirt", "a:stone", "a:hammer", "gtceu:mv_emitter"})
        )
        code, output = self.run_generator()
        self.assertEqual(code, 1)
        self.assertIn('one/emitter ("MV Emitter"): asks for gtceu:mv_emitter, which no shop sells', output)
        self.assertFalse(os.path.exists(os.path.join(self.root, "config")))
        sold = [("a:dirt", 4, "Dirt"), ("gtceu:mv_emitter", 1, "Emitter")]
        shop.SHOP = [("lv", "Shop", "a:stone", {"Raw Materials": sold})]
        gen_quests.prices.item_costs = lambda exports: {"a:stone": 1, "a:dirt": 2, "gtceu:mv_emitter": 9}
        self.assertEqual(self.run_generator()[0], 0)

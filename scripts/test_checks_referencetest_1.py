# ruff: noqa: F401,F811
from test_checks_shared import References, fake_exports, quest_problems, snbt, unittest
from test_checks_support_referencetest import ReferenceTestFixture


class ReferenceTestPart1(ReferenceTestFixture, unittest.TestCase):
    def test_accepts_real_ids(self):
        self.assertEqual(
            self.problems("""
            // event.remove({id: 'a:comment'})
            event.remove({id: 'a:old'}); event.remove({type: 'a:crushing'}); event.remove({output: 'a:dirt'})
            event.shaped('2x a:stone', ['X'], {X: '#a:rocks'}).id('a:stone_recipe')
            event.recipes.gtceu.macerator('odd:new').itemInputs('a:dirt').inputFluids('a:water 100')
            // check_pack: recipes
            for (const id of ['a:old', 'a:stone_recipe']) event.remove({id: id})
            // check_pack: end
        """),
            [],
        )

    def test_reports_wrong_ids(self):
        for script, text in (
            ("event.remove({id: 'a:never'})", "never existed"),
            ("event.remove({id: ['a:old', 'a:never']})", "a:never"),
            ("event.remove({type: 'a:never'})", "unknown recipe type"),
            ("event.shapeless('a:never', ['a:dirt'])", "unknown item"),
            ("event.shapeless('a:stone', ['#a:never'])", "unknown tag"),
            ("event.shapeless('a:stone', ['a:dirt']).id('a:never')", "failed to load"),
            ("event.recipes.gtceu.bender('odd:new')", "odd:bender/new"),
            ("event.shapeless('a:old', ['a:dirt'])", "unknown item"),
        ):
            with self.subTest(script):
                found = self.problems(script)
                self.assertEqual(len(found), 1, found)
                self.assertIn(text, found[0])

    def test_finds_a_removal_that_gregtech_undid(self):
        self.assertEqual(References(fake_exports()).failed_removals(), ["a:macerate_stone"])

    def test_an_item_that_is_only_a_recipe_id_gets_a_hint(self):
        self.assertIn("there is a recipe with this ID", self.problems("event.shapeless('a:stone_recipe', [])")[0])

    def test_reports_quest_ids(self):
        data = snbt.parse(
            '{ quests: [{ id: "0000000000000001", dependencies: ["2"] icon: { id: "a:no", Count: 1b }\n'
            'tasks: [{ id: "8000000000000000", item: "a:dirt", type: "item" }\n'
            '{ fluid: "a:no", type: "fluid" }] }] }'
        )
        self.assertEqual(len(list(quest_problems({"q": data}, fake_exports()))), 4)

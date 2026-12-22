"""Tests for the checking tools. They need no server export.

Usage: python scripts/test_checks.py
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

import gen_quests  # noqa: E402
import snbt  # noqa: E402
from checks.gregtech import GregTech  # noqa: E402
from checks.references import References, quest_problems  # noqa: E402
from checks.rules import Rule, Slot, need  # noqa: E402
from checks.solver import ENDLESS, Solver  # noqa: E402
from quest_data import check, command, fluid, item, quest, reward  # noqa: E402


def fake_exports():
    return types.SimpleNamespace(
        items={"a:dirt", "a:stone", "a:hammer"}, blocks={"a:stone"}, fluids={"a:water"},
        item_tags={"a:rocks": ["a:stone"]}, block_tags={}, fluid_tags={},
        recipes=[{"id": "a:stone_recipe", "json": {}}, {"id": "odd:macerator/new", "json": {}},
                 {"id": "a:macerate_stone", "json": {"category": "gtceu:macerator_recycling"}}],
        removed_recipe_ids={"a:old", "a:stone_recipe", "a:macerate_stone"}, recipe_types={"a:crushing"})


class SolverTest(unittest.TestCase):
    def test_finite_supply_limits_what_it_can_make(self):
        rules = [Rule("wall", [Slot(("rock",), 4, True)], [("wall", 1)]),
                 Rule("tower", [Slot(("wall",), 3, True)], [("tower", 1)])]
        solver = Solver(rules, {"rock": 10})
        self.assertEqual(solver.supply["wall"], 2)
        self.assertFalse(solver.reaches("tower"))
        self.assertTrue(Solver(rules, {"rock": 12}).reaches("tower"))

    def test_a_loop_that_makes_more_than_it_uses_is_endless(self):
        solver = Solver([Rule("farm", [Slot(("seed",), 1, True)], [("seed", 2)])], {"seed": 1})
        self.assertEqual(solver.supply["seed"], ENDLESS)

    def test_a_tool_is_not_used_up(self):
        rules = [Rule("crush", [need("hammer"), Slot(("rock",), 1, True)], [("gravel", 1)])]
        self.assertEqual(Solver(rules, {"hammer": 1, "rock": ENDLESS}).supply["gravel"], ENDLESS)

    def test_banning_a_gate_takes_away_what_is_behind_it(self):
        rules = [Rule("open", [need("gate", "bypass")], [("prize", 1)])]
        self.assertFalse(Solver(rules, {"gate": 1}, banned=["gate"]).reaches("prize"))
        self.assertTrue(Solver(rules, {"gate": 1, "bypass": 1}, banned=["gate"]).reaches("prize"))

    def test_missing_ingredient_is_not_the_thing_itself_in_another_shape(self):
        rules = [Rule("pack", [Slot(("nugget",), 9, True)], [("ingot", 1)]),
                 Rule("split", [Slot(("ingot",), 1, True)], [("nugget", 9)]),
                 Rule("smelt", [Slot(("ore",), 1, True)], [("ingot", 1)])]
        self.assertEqual(Solver(rules, {}).missing_for("ingot"), (["ore"], ["ore"]))


class DrillingRigTest(unittest.TestCase):
    def reachable(self, start):
        rig, casing, hatch = "gtceu:mv_fluid_drilling_rig", "gtceu:casing", "gtceu:ulv_energy_input_hatch"
        machine = {"id": rig, "tier": 2, "multiblock": True, "recipe_types": ["gtceu:dummy"], "output_limits": {},
                   "structures": [[rig, casing, hatch]]}
        veins = [{"fluid": "a:oil", "weight": 20, "dimensions": ["minecraft:overworld"]},
                 {"fluid": "a:gas", "weight": 20, "dimensions": ["minecraft:the_nether"]},
                 {"fluid": "a:brine", "weight": 0, "dimensions": ["minecraft:overworld"]}]
        exports = types.SimpleNamespace(
            items={rig, casing, hatch, "gtceu:mv_energy_input_hatch"},
            gregtech={"machines": [machine], "coils": [], "fluid_veins": veins,
                      "recipe_types": [{"id": "gtceu:dummy", "group": "dummy", "proxies": []}]})
        solver = Solver(GregTech(exports, None).setup, dict.fromkeys([rig, casing, *start], 1))
        return {key for key in solver.supply if key.startswith("fluid:")}

    def test_pumps_the_veins_of_dimensions_a_player_can_reach(self):
        self.assertEqual(self.reachable(["gtceu:mv_energy_input_hatch", "@power:2"]), {"fluid:a:oil"})

    def test_needs_power_and_a_hatch_of_its_own_tier(self):
        self.assertEqual(self.reachable(["gtceu:mv_energy_input_hatch", "@power:1"]), set())
        self.assertEqual(self.reachable(["gtceu:ulv_energy_input_hatch", "@power:2"]), set())


class ReferenceTest(unittest.TestCase):
    def problems(self, script):
        references = References(fake_exports())
        references.check_script("x.js", script)
        return references.problems

    def test_accepts_real_ids(self):
        self.assertEqual(self.problems("""
            // event.remove({id: 'a:comment'})
            event.remove({id: 'a:old'}); event.remove({type: 'a:crushing'}); event.remove({output: 'a:dirt'})
            event.shaped('2x a:stone', ['X'], {X: '#a:rocks'}).id('a:stone_recipe')
            event.recipes.gtceu.macerator('odd:new').itemInputs('a:dirt').inputFluids('a:water 100')
            // check_pack: recipes
            for (const id of ['a:old', 'a:stone_recipe']) event.remove({id: id})
            // check_pack: end
        """), [])

    def test_reports_wrong_ids(self):
        for script, text in (
                ("event.remove({id: 'a:never'})", "never existed"),
                ("event.remove({id: ['a:old', 'a:never']})", "a:never"),
                ("event.remove({type: 'a:never'})", "unknown recipe type"),
                ("event.shapeless('a:never', ['a:dirt'])", "unknown item"),
                ("event.shapeless('a:stone', ['#a:never'])", "unknown tag"),
                ("event.shapeless('a:stone', ['a:dirt']).id('a:never')", "failed to load"),
                ("event.recipes.gtceu.bender('odd:new')", "odd:bender/new"),
                ("event.shapeless('a:old', ['a:dirt'])", "unknown item")):
            with self.subTest(script):
                found = self.problems(script)
                self.assertEqual(len(found), 1, found)
                self.assertIn(text, found[0])

    def test_finds_a_removal_that_gregtech_undid(self):
        self.assertEqual(References(fake_exports()).failed_removals(), ["a:macerate_stone"])

    def test_an_item_that_is_only_a_recipe_id_gets_a_hint(self):
        self.assertIn("there is a recipe with this ID", self.problems("event.shapeless('a:stone_recipe', [])")[0])

    def test_reports_quest_ids(self):
        data = snbt.parse('{ quests: [{ id: "0000000000000001", dependencies: ["2"] icon: { id: "a:no", Count: 1b }\n'
                          'tasks: [{ id: "8000000000000000", item: "a:dirt", type: "item" }\n'
                          '{ fluid: "a:no", type: "fluid" }] }] }')
        self.assertEqual(len(list(quest_problems({"q": data}, fake_exports()))), 4)

    def test_generated_ids_fit_in_a_signed_number(self):
        for number in range(200):
            self.assertLess(int(gen_quests.qid("chapter", str(number)), 16), 2 ** 63)


class GeneratorTest(unittest.TestCase):
    """Runs the generator on made-up chapters in a temporary repository."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.saved = gen_quests.book, gen_quests.load_exports, gen_quests.importlib
        self.modules = {
            "one": types.SimpleNamespace(TITLE="One", ICON="a:dirt", GROUP="first", QUESTS=[
                quest("start", "Start", 0, 0, [item("a:dirt", 8, consume=True), fluid("a:water", 500), check()],
                      rewards=[reward("a:stone", 2), command("/say hi {p}")], repeat=True, cooldown=60)]),
            "two": types.SimpleNamespace(TITLE="Two", ICON="a:dirt", GROUP="second", QUESTS=[
                quest("next", 'The "next" one', 1, 0.5, check(), after=["one/start"], icon="a:hammer", hidden=True)]),
        }
        gen_quests.book = types.SimpleNamespace(
            GROUPS=[("first", "First"), ("second", "Second")], CHAPTERS=["one", "two"], BOOK_ICON="a:dirt", BOOK="{ }\n")
        gen_quests.load_exports = lambda root: fake_exports()
        gen_quests.importlib = types.SimpleNamespace(import_module=lambda name: self.modules[name.split(".")[1]])
        self.addCleanup(self.restore)

    def restore(self):
        gen_quests.book, gen_quests.load_exports, gen_quests.importlib = self.saved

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

    def test_writes_nothing_when_something_is_wrong(self):
        quests = self.modules["one"].QUESTS
        for bad, text in ((quest("x", "X", 0, 0, item("a:no")), "unknown item"),
                          (quest("x", "X", 0, 0, fluid("a:no")), "unknown fluid"),
                          (quest("x", "X", 0, 0, check(), after=["two/no"]), "unknown dependency"),
                          (quest("x", "X", 0, 0, check(), after=["x"]), "depends on itself"),
                          (quest("start", "X", 0, 0, check()), "used twice"),
                          (quest("x", "X\u2014", 0, 0, check()), "non-ASCII")):
            with self.subTest(text):
                self.modules["one"].QUESTS = quests + [bad]
                code, output = self.run_generator()
                self.assertEqual(code, 1)
                self.assertIn(text, output)
                self.assertFalse(os.path.exists(os.path.join(self.root, "config")))


if __name__ == "__main__":
    unittest.main()

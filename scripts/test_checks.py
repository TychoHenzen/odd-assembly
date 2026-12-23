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
from checks.adapter import Context  # noqa: E402
from checks.gregtech import GregTech  # noqa: E402
from checks.recipes import ADAPTERS  # noqa: E402
from checks.references import References, quest_problems  # noqa: E402
from checks.rules import Reader, Rule, Slot, need  # noqa: E402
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


class AdapterTest(unittest.TestCase):
    """Runs the adapters of the mods with several recipe types on small recipes."""

    def adapt(self, recipe):
        exports = types.SimpleNamespace(
            items={"botania:apothecary_default", "exnihilosequentia:oak_barrel"}, fluids={"a:water"},
            block_items={"a:wire": "a:dust"}, item_tags={"a:rocks": ["a:stone", "a:slate"]}, fluid_tags={},
            block_tags={"a:logs": ["a:oak", "a:birch"]})
        found = list(ADAPTERS[recipe["type"]](recipe, Context(Reader(exports), {}, ADAPTERS)))
        self.assertLessEqual(len(found), 1)
        return found[0] if found else ([], [])

    def used(self, slots):
        """The amount that a recipe takes of each thing, without what it gives back."""
        return {slot.options[0]: slot.amount for slot in slots if slot.consumed}

    def kept(self, slots):
        return {slot.options[0]: slot.amount for slot in slots if not slot.consumed}

    def test_create_machines_need_rotation_and_heat(self):
        slots, made = self.adapt({
            "type": "create:mixing", "heatRequirement": "superheated", "ingredients": [{"item": "a:dirt"}],
            "results": [{"item": "a:stone", "count": 2}, {"item": "a:gold", "chance": 0}]})
        self.assertEqual(self.kept(slots), {
            "create:mechanical_mixer": 1, "create:basin": 1, "@rotation": 1, "@superheated": 1})
        self.assertEqual(made, [("a:stone", 2)])

    def test_haunting_needs_soul_fire(self):
        slots, _ = self.adapt({"type": "create:haunting", "ingredients": [{"item": "a:dirt"}],
                               "results": [{"item": "a:stone"}]})
        self.assertIn(need("minecraft:soul_campfire", "minecraft:soul_sand", "minecraft:soul_soil"), slots)

    def test_a_deployer_can_keep_its_tool(self):
        recipe = {"type": "create:deploying", "ingredients": [{"item": "a:dirt"}, {"item": "a:axe"}],
                  "results": [{"item": "a:stone"}]}
        self.assertEqual(self.used(self.adapt(recipe)[0]), {"a:dirt": 1, "a:axe": 1})
        slots, _ = self.adapt({**recipe, "keepHeldItem": True})
        self.assertEqual(self.used(slots), {"a:dirt": 1})
        self.assertIn("a:axe", self.kept(slots))

    def test_mechanical_crafting_needs_a_crafter_for_each_cell(self):
        slots, made = self.adapt({
            "type": "create:mechanical_crafting", "pattern": ["XXXX", " Y  "],
            "key": {"X": {"item": "a:dirt"}, "Y": {"item": "a:stone"}}, "result": {"item": "a:wheel"}})
        self.assertEqual(self.kept(slots)["create:mechanical_crafter"], 5)
        self.assertEqual(made, [("a:wheel", 1)])

    def test_sequenced_assembly_repeats_its_steps_and_ignores_scrap(self):
        slots, made = self.adapt({
            "type": "create:sequenced_assembly", "ingredient": {"item": "a:plate"}, "loops": 5,
            "transitionalItem": {"item": "a:unfinished"},
            "sequence": [
                {"type": "create:deploying", "ingredients": [{"item": "a:unfinished"}, {"item": "a:cog"}]},
                {"type": "create:pressing", "ingredients": [{"item": "a:unfinished"}]}],
            "results": [{"item": "a:mechanism", "chance": 120.0}, {"item": "a:scrap", "chance": 8.0}]})
        self.assertEqual(self.used(slots), {"a:plate": 1, "a:cog": 5})
        self.assertEqual(self.kept(slots), {"create:deployer": 1, "@rotation": 1, "create:mechanical_press": 1})
        self.assertEqual(made, [("a:mechanism", 1)])

    def test_the_runic_altar_gives_runes_back(self):
        slots, made = self.adapt({
            "type": "botania:runic_altar", "ingredients": [{"item": "botania:rune_water"}, {"item": "a:dirt"}],
            "mana": 8000, "output": {"item": "botania:rune_spring", "count": 1}})
        self.assertEqual(self.used(slots), {"botania:livingrock": 1, "a:dirt": 1})
        self.assertLessEqual({"@mana", "botania:rune_water", "botania:runic_altar"}, self.kept(slots).keys())
        self.assertEqual(made, [("botania:rune_spring", 1)])

    def test_botania_reads_blocks(self):
        slots, made = self.adapt({"type": "botania:pure_daisy", "input": {"type": "tag", "tag": "a:logs"},
                                  "output": {"name": "a:living"}})
        self.assertIn(Slot(("a:oak", "a:birch"), 1, True), slots)
        self.assertEqual(made, [("a:living", 1)])
        slots, _ = self.adapt({"type": "botania:mana_infusion", "input": {"item": "a:dirt"},
                               "catalyst": {"type": "block", "block": "a:wire"}, "output": {"item": "a:stone"}})
        self.assertIn("a:dust", self.kept(slots))

    def test_botania_wrappers_hold_other_recipes(self):
        _, made = self.adapt({"type": "botania:gog_alternation", "gog": {}, "base": {
            "type": "botania:petal_apothecary", "reagent": {"item": "a:seed"}, "ingredients": [{"item": "a:petal"}],
            "output": {"item": "a:flower"}}})
        self.assertEqual(made, [("a:flower", 1)])

    def test_blood_magic_asks_for_a_strong_enough_altar_orb_and_gem(self):
        slots, _ = self.adapt({"type": "bloodmagic:altar", "upgradeLevel": 2, "input": {"item": "a:dirt"},
                               "output": {"item": "a:stone"}})
        self.assertIn(need("@altar:2"), slots)
        slots, _ = self.adapt({"type": "bloodmagic:alchemytable", "upgradeLevel": 3, "input": [{"item": "a:dirt"}],
                               "output": {"item": "a:stone"}})
        self.assertIn(need("bloodmagic:magicianbloodorb", "bloodmagic:masterbloodorb", "bloodmagic:archmagebloodorb"),
                      slots)
        slots, _ = self.adapt({"type": "bloodmagic:soulforge", "minimumDrain": 300.0, "drain": 4.0,
                               "input0": {"item": "a:dirt"}, "output": {"item": "a:stone"}})
        self.assertIn(need("bloodmagic:soulgemcommon", "bloodmagic:soulgemgreater"), slots)

    def test_blood_magic_reads_byproducts_and_effects(self):
        recipe = {"type": "bloodmagic:arc", "input": {"item": "a:dirt"}, "inputsize": 2, "tool": {"item": "a:tool"},
                  "output": {"item": "a:stone"}, "addedoutput": [
                      {"type": {"item": "a:gold"}, "chance": 0.5, "mainchance": 0.0},
                      {"type": {"item": "a:never"}, "chance": 0.0, "mainchance": 0.0}]}
        slots, made = self.adapt(recipe)
        self.assertEqual(self.used(slots), {"a:dirt": 2})
        self.assertEqual(made, [("a:stone", 1), ("a:gold", 1)])
        self.assertEqual(self.adapt({"type": "bloodmagic:array", "output": {"item": "minecraft:bedrock"}}), ([], []))

    def test_a_crafting_grid_gives_a_blood_orb_back(self):
        slots, _ = self.adapt({"type": "minecraft:crafting_shapeless", "result": {"item": "a:stone"}, "ingredients": [
            {"item": "a:dirt"}, {"type": "bloodmagic:bloodorb", "orb_tier": 4}]})
        self.assertIn(need("bloodmagic:masterbloodorb", "bloodmagic:archmagebloodorb"), slots)

    def test_lychee_reads_blocks_and_nested_actions(self):
        slots, made = self.adapt({
            "type": "lychee:block_crushing", "item_in": [{"item": "a:dirt"}], "landing_block": "#a:logs", "post": [
                {"type": "drop_item", "item": "a:stone", "count": 3},
                {"type": "random", "entries": [{"type": "place", "block": "a:wire"}, {"type": "place", "block": "*"}]},
                {"type": "hurt", "damage": 1}]})
        self.assertEqual(self.used(slots), {"a:dirt": 1})
        self.assertEqual(self.kept(slots), {"minecraft:anvil": 1, "a:oak": 1})
        self.assertEqual(made, [("a:stone", 3), ("a:dust", 1)])
        slots, _ = self.adapt({"type": "lychee:item_exploding", "item_in": {"item": "a:dirt"},
                               "post": {"type": "drop_item", "item": "a:stone"}})
        self.assertIn(need("minecraft:tnt", "gtceu:powderbarrel"), slots)

    def test_ae2_items_change_in_water_or_in_an_explosion(self):
        recipe = {"type": "ae2:transform", "ingredients": [{"item": "a:dirt"}], "result": {"item": "a:gem"}}
        slots, made = self.adapt(recipe)
        self.assertEqual((self.kept(slots), self.used(slots), made),
                         ({"fluid:minecraft:water": 1}, {"a:dirt": 1}, [("a:gem", 1)]))
        slots, _ = self.adapt({**recipe, "circumstance": {"type": "explosion"}})
        self.assertIn("minecraft:tnt", self.kept(slots))

    def test_the_reaction_chamber_reads_amounts_and_fluids(self):
        slots, made = self.adapt({
            "type": "advanced_ae:reaction", "fluid": {"fluidStack": {"Amount": 100, "FluidName": "a:water"}},
            "input_items": [{"amount": 4, "ingredient": {"item": "a:dirt"}}],
            "output": {"#": 1000, "#c": "ae2:f", "id": "a:slime"}})
        self.assertEqual(self.used(slots), {"a:dirt": 4})
        self.assertIn("fluid:a:water", self.kept(slots))
        self.assertEqual(made, [("fluid:a:slime", 1000)])

    def test_a_difference_leaves_out_what_it_subtracts(self):
        slots, _ = self.adapt({
            "type": "ae2:charger", "result": {"item": "a:gem"},
            "ingredient": {"type": "forge:difference", "base": {"tag": "a:rocks"}, "subtracted": {"item": "a:stone"}}})
        self.assertEqual(self.used(slots), {"a:slate": 1})

    def test_extended_crafting_needs_a_table_that_fits(self):
        recipe = {"type": "extendedcrafting:shaped_table", "pattern": ["XXXXX", "  X  "],
                  "key": {"X": {"item": "a:dirt"}}, "result": {"item": "a:stone"}}
        self.assertEqual(self.adapt(recipe)[0][0].options[::2], (
            "extendedcrafting:advanced_table", "extendedcrafting:elite_table", "extendedcrafting:ultimate_table"))
        self.assertEqual(self.adapt({**recipe, "tier": 4})[0][0].options[0], "extendedcrafting:ultimate_table")

    def test_a_tap_keeps_its_log_and_takes_a_bucket(self):
        slots, made = self.adapt({
            "type": "treetap:tap_extract", "log": {"item": "a:log"}, "harvest_item": {"item": "minecraft:bucket"},
            "result": {"item": "odd:latex_bucket"}})
        self.assertEqual(self.used(slots), {"minecraft:bucket": 1})
        self.assertEqual(self.kept(slots), {"treetap:tap": 1, "minecraft:bucket": 1, "a:log": 1})
        self.assertEqual(made, [("odd:latex_bucket", 1)])

    def test_a_barrel_uses_up_the_fluid_and_the_item(self):
        slots, made = self.adapt({
            "type": "exnihilosequentia:precipitate", "fluid": {"fluid": "odd:latex", "amount": 1000},
            "input": {"item": "a:sulfur"}, "result": {"item": "odd:latex_block", "count": 1}})
        self.assertEqual(self.used(slots), {"fluid:odd:latex": 1000, "a:sulfur": 1})
        self.assertEqual(made, [("odd:latex_block", 1)])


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

"""Tests for the checking tools. They need no server export.

Usage: python scripts/test_checks.py [--offline]
"""
import collections
import contextlib
import importlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import types
import unittest
from typing import NamedTuple
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

import check_pack  # noqa: E402
import gen_fields  # noqa: E402
import chapters as book  # noqa: E402
import gen_quests  # noqa: E402
import goods  # noqa: E402
import layout  # noqa: E402
import prices  # noqa: E402
import shop  # noqa: E402
import snbt  # noqa: E402
from checks import costs  # noqa: E402
from checks.adapter import Context  # noqa: E402
from checks import coil, essentials, exports, factory, gates, graph  # noqa: E402
from checks import insulator, lychee, needs, questbook, rechiseled  # noqa: E402
from checks import stations, waits  # noqa: E402
from checks import pack as pack_checks  # noqa: E402
from checks import pack_display  # noqa: E402
from checks.gregtech import GregTech  # noqa: E402
from checks.recipes import ADAPTERS  # noqa: E402
from checks.references import References, quest_problems, read_quests  # noqa: E402
from checks.rules import Reader, Rule, Slot, UnknownIngredient, need  # noqa: E402
from checks.solver import ENDLESS, Solver  # noqa: E402
from prices import Prices  # noqa: E402
from quest_data import check, command, fluid, gate, item, quest, reward  # noqa: E402
from test_hv import COIN_CHAIN, HighVoltageTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_hv_parts import HvPartsTest  # noqa: E402, F401
from test_fixture_placement import FixturePlacementTest  # noqa: E402, F401
from test_ev_controllers import EvControllersTest  # noqa: E402, F401
from test_ev_parts import EvPartsTest  # noqa: E402, F401
from test_forms_ae2 import Ae2FormsTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_field_core import FieldCoreTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_plastic_etching import PlasticEtchingTest  # noqa: E402, F401
from test_forms_export import FormExportTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_forms_mechanism import FormMechanismTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_forms_quests import FormQuestTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_forms_precision_quests import PrecisionQuestTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_machine_gate_export import MachineGateExportTest  # noqa: E402, F401
from test_machine_gates import MachineGateScriptsTest  # noqa: E402, F401
from test_create_gates import CreateGateTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_forms_parts import FormPartsTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_forms_scripts import FormScriptsTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_create_form_scripts import CreateFormScriptsTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_hv_create import HvCreatePartsTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_ev_create import EvCreateTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_ore_factory import OreFactoryTest  # noqa: E402, F401  (unittest.main runs it from here)
from test_spawn_rewards import SpawnRewardParity  # noqa: E402, F401

OFFLINE = "--offline" in sys.argv
if OFFLINE:
    sys.argv.remove("--offline")
    FormExportTest = unittest.skip("offline run, CI checks the fresh export")(FormExportTest)


def world_sites():
    """Loads scripts/test-turtles/sites.py and builds the sites of the world test. Returns (module, built)."""
    spec = importlib.util.spec_from_file_location("sites", os.path.join(HERE, "test-turtles", "sites.py"))
    sites = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sites)
    built = sites.Sites()
    sites.world(built)
    return sites, built


def field_sites():
    spec = importlib.util.spec_from_file_location("sites", os.path.join(HERE, "test-turtles", "sites.py"))
    sites = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sites)
    built = sites.Sites()
    sites.fields(built)
    return sites, built


def require_ev_field_batches(test, sites, built):
    index = sites.FIELD_NAMES.index("ev_motor_core")
    x, y, z = 8, 101 + 12 * index, 8
    commands = sites.placement.commands("fields", built.commands)
    test.assertIn(f"setblock {x} {y} {z - 6} compactcrafting:field_projector", commands)
    active = f"setblock {x + 6} {y} {z} compactcrafting:field_projector[facing=west,field=medium]"
    test.assertIn(active, commands)
    turtle = built.turtles[index]
    test.assertEqual(turtle["jobs"], ["field ev_motor_core 2"])
    test.assertEqual(turtle["done"], "end field ev_motor_core 2")
    product = sites.placement.chest("fields", built.chests[index])
    test.assertEqual(product["at"], f"{x} {y + 4} {z - 1}")
    test.assertIn({"item": "odd:ev_motor_core", "count": 4}, product["wants"])


def ev_field_shape(field):
    return tuple(tuple(map(len, layer)) for layer in field["layers"])


def server_scripts():
    """Maps the file name of each KubeJS server script to its text."""
    folder = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts")
    scripts = {}
    for name in sorted(os.listdir(folder)):
        if name.endswith(".js"):
            with open(os.path.join(folder, name), newline="") as file:
                scripts[name] = file.read()
    return scripts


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

    def reader(self):
        return Reader(types.SimpleNamespace(
            items={"botania:apothecary_default", "exnihilosequentia:oak_barrel"}, fluids={"a:water"},
            block_items={"a:wire": "a:dust"}, item_tags={"a:rocks": ["a:stone", "a:slate"]}, fluid_tags={},
            block_tags={"a:logs": ["a:oak", "a:birch"]}))

    def adapted(self, recipe):
        """Every recipe that the adapter of the type makes of this one, each as (slots, outputs)."""
        return list(ADAPTERS[recipe["type"]](recipe, Context(self.reader(), {}, ADAPTERS)))

    def adapt(self, recipe):
        found = self.adapted(recipe)
        self.assertLessEqual(len(found), 1)
        if not found:
            return [], []
        return found[0]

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

    def test_a_field_takes_every_block_of_its_pattern(self):
        slots, made = self.adapt({
            "type": "compactcrafting:miniaturization", "recipeSize": 3, "catalyst": {"id": "a:pearl"},
            "layers": [{"type": "compactcrafting:filled", "component": "W"},
                       {"type": "compactcrafting:hollow", "wall": "W"},
                       {"type": "compactcrafting:mixed",
                        "pattern": [["W", "-", "W"], ["-", "X", "-"], ["W", "-", "W"]]}],
            "components": {"W": {"type": "compactcrafting:block", "block": "a:wall"},
                           "X": {"type": "compactcrafting:block", "block": "a:core"}},
            "outputs": [{"id": "a:box", "Count": 2}]})
        used = self.used(slots)
        self.assertEqual((used["a:wall"], used["a:core"], used["a:pearl"]), (9 + 8 + 4, 1, 1))
        self.assertEqual(made, [("a:box", 2)])

    DIP = {"type": "lychee:item_inside", "item_in": {"item": "a:dirt"}, "block_in": {"blocks": ["a:mud"]}, "post": [
        {"type": "drop_item", "item": "a:brick"},
        {"type": "place", "block": "minecraft:air", "contextual": {"type": "chance", "chance": 0.125}}]}

    def test_a_pool_lasts_for_several_items(self):
        slots, made = self.adapt(self.DIP)
        self.assertEqual(self.used(slots), {"a:dirt": 8, "a:mud": 1})
        self.assertEqual(made, [("a:brick", 8)])

    def test_random_drops_count_by_their_odds(self):
        recipe = {"type": "lychee:block_crushing", "post": {
            "type": "random", "rolls": {"min": 1, "max": 2}, "entries": [
                {"type": "drop_item", "item": "a:iron", "weight": 3},
                {"type": "drop_item", "item": "a:tin", "weight": 1}]}}
        exports = types.SimpleNamespace(
            items=set(), fluids=set(), block_items={}, item_tags={}, fluid_tags={}, block_tags={})
        lost = lychee.missed(recipe, Reader(exports))
        self.assertAlmostEqual(lost["a:iron"], 1 - 1.5 * 0.75)
        self.assertAlmostEqual(lost["a:tin"], 1 - 1.5 * 0.25)

    def test_an_empty_block_predicate_is_an_error(self):
        # LycheeJS writes this when a script gives it a plain string.
        with self.assertRaises(UnknownIngredient):
            self.adapt({**self.DIP, "block_in": {}})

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

    def test_the_entropy_manipulator_stays_in_the_hand_and_uses_up_what_it_works_on(self):
        # E1: the manipulator is a gate only when the checks read its recipes.
        slots, made = self.adapt({
            "type": "ae2:entropy", "mode": "heat", "input": {"block": {"id": "a:wire"}},
            "output": {"block": {"id": "a:stone"}, "drops": [{"item": "a:gem"}]}})
        self.assertEqual((self.kept(slots), self.used(slots)), ({"ae2:entropy_manipulator": 1}, {"a:dust": 1}))
        self.assertEqual(made, [("a:stone", 1), ("a:gem", 1)])
        slots, made = self.adapt({"type": "ae2:entropy", "mode": "cool", "input": {"fluid": {"id": "a:water"}},
                                  "output": {"fluid": {"id": "a:slime"}}})
        self.assertEqual(self.used(slots), {"fluid:a:water": 1000})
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

    SPEED = {"type": "botania:brew", "brew": "botania:speed",
             "ingredients": [{"item": "minecraft:nether_wart"}, {"item": "minecraft:sugar"}]}

    def test_an_ingredient_that_asks_for_one_brew_reads_as_that_brew(self):
        # The item ID of a vial alone cannot tell two brews apart, and an MV pump takes the brew of speed (#31).
        wanted = {"type": "forge:partial_nbt", "item": "botania:brew_vial", "nbt": '{brewKey:"botania:speed"}'}
        self.assertEqual(self.reader().slot(wanted).options, ("botania:brew_vial[botania:speed]",))
        self.assertEqual(self.reader().slot({"item": "botania:brew_vial"}).options, ("botania:brew_vial",))

    def test_the_brewery_fills_a_vial_or_a_flask_with_the_brew(self):
        self.assertEqual([made for _, made in self.adapted(self.SPEED)], [
            [("botania:brew_vial[botania:speed]", 1)], [("botania:brew_flask[botania:speed]", 1)]])

    def test_the_brewery_needs_mana_and_an_empty_vial_besides_the_ingredients(self):
        slots = self.adapted(self.SPEED)[0][0]
        self.assertEqual(self.kept(slots), {"botania:brewery": 1, "@mana": 1})
        self.assertEqual(self.used(slots), {"botania:vial": 1, "minecraft:nether_wart": 1, "minecraft:sugar": 1})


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

    def test_the_four_gregtech_forms_make_their_gate_fluids(self):
        text = server_scripts()["mv_machine_gates.js"]
        expected = {
            "brewery": "odd:brewery_mash",
            "fermenter": "odd:fermented_mash",
            "gas_collector": "odd:collected_air",
            "air_scrubber": "odd:scrubbed_air",
        }
        for machine, output in expected.items():
            with self.subTest(machine):
                self.assertIn(f"event.recipes.gtceu.{machine}('odd:{output.split(':')[1]}'", text)
                self.assertIn(f".outputFluids('{output} 100')", text)
        self.assertIn(".itemInputs('minecraft:oak_log')", text)
        self.assertIn(".itemInputs('gtceu:fluid_filter')", text)
        self.assertIn(".itemInputs('gtceu:charcoal_dust')", text)

    def test_phenolic_board_steps_each_take_one_fluid_at_lv(self):
        board = server_scripts()["phenolic_boards.js"]
        steps = [
            ("odd:phenolic_board_fibre", "gtceu:glue", 100, "2x odd:smoked_sawdust", "2x odd:phenolic_board_fibre"),
            ("odd:phenolic_board_bonded", "odd:molten_resin", 250, "2x odd:phenolic_board_fibre",
             "2x odd:phenolic_board_bonded"),
            ("odd:phenolic_board_fermented", "odd:fermented_mash", 100, "2x odd:phenolic_board_bonded",
             "2x odd:phenolic_board_fermented"),
            ("odd:phenolic_board", "odd:scrubbed_air", 100, "2x odd:phenolic_board_fermented",
             "2x gtceu:phenolic_circuit_board"),
        ]
        for recipe, fluid_id, amount, ingredient, output in steps:
            match = re.search(r"event\.recipes\.gtceu\.assembler\('" + re.escape(recipe) +
                              r"'\)(.*?)(?=event\.recipes|$)", board, re.S)
            with self.subTest(recipe=recipe):
                self.assertIsNotNone(match, recipe)
                statement = match.group(1)
                self.assertIn(f".inputFluids('{fluid_id} {amount}')", statement)
                self.assertEqual(statement.count(".inputFluids("), 1)
                self.assertIn(ingredient, statement)
                self.assertIn(f".itemOutputs('{output}')", statement)
                self.assertIn(".EUt(16)", statement)

    def test_the_three_intermediate_phenolic_parts_are_registered(self):
        path = os.path.join(os.path.dirname(HERE), "kubejs", "startup_scripts", "mv_board_parts.js")
        with open(path, encoding="utf-8") as file:
            parts = file.read()
        for part in ("phenolic_board_fibre", "phenolic_board_bonded", "phenolic_board_fermented"):
            self.assertIn(f"event.create('odd:{part}')", parts)

    def test_the_assembler_presses_the_slate_into_the_bare_phenolic_board(self):
        script = server_scripts()["phenolic_boards.js"]
        # The wood dust is smoked first (stations.js), so only smoked sawdust goes into the assembler.
        # Without this remove GregTech's own recipe makes bare boards from wood dust and glue, slate or no slate.
        remove = "event.remove({ output: 'gtceu:phenolic_circuit_board' })"
        self.assertEqual(script.count(remove), 1)
        self.assertLess(script.index(remove), script.index("gtceu.assembler('odd:phenolic_board')"))
        assembler = script[script.index(remove):]
        for part in ("2x odd:smoked_sawdust", "'bloodmagic:blankslate'", "'gtceu:glue 100'",
                     "'2x gtceu:phenolic_circuit_board'"):
            self.assertIn(part, assembler)
        blood = server_scripts()["blood_magic.js"]
        etching = blood[blood.index("event.remove({ output: 'gtceu:phenolic_printed"):blood.index("A heart valve")]
        self.assertNotIn("blankslate", etching)
        self.assertNotIn("event.shaped", etching)
        for part in ("iron_iii_chloride: 100", "sodium_persulfate: 200", "'4x #forge:foils/silver'",
                     "'gtceu:phenolic_printed_circuit_board'"):
            self.assertIn(part, etching)

    def test_hv_emitters_and_sensors_take_the_seasonal_runes(self):
        script = server_scripts()["botania.js"]
        for part_name, runes in (
                ("emitter", ("botania:rune_spring", "botania:rune_summer")),
                ("sensor", ("botania:rune_autumn", "botania:rune_winter"))):
            remove = f"event.remove({{ output: 'gtceu:hv_{part_name}' }})"
            recipe = f"gtceu.assembler('odd:hv_{part_name}')"
            self.assertEqual(script.count(remove), 1)
            self.assertLess(script.index(remove), script.index(recipe))
            section = script[script.index(remove):script.index(recipe) + 500]
            for rune in runes:
                self.assertIn(rune, section)
        self.assertIn("'botania:rune_fire', 'botania:rune_air'", script)
        self.assertIn("'botania:rune_water', 'botania:rune_earth'", script)

    def test_every_plastic_board_recipe_takes_a_reinforced_slate(self):
        script = server_scripts()["plastic_boards.js"]
        remove = "event.remove({ output: 'gtceu:plastic_circuit_board' })"
        self.assertEqual(script.count(remove), 1)
        self.assertIn("'bloodmagic:reinforcedslate'", script)
        self.assertIn("'8x #forge:foils/copper'", script)
        self.assertIn("'#forge:sulfuric_acid 500'", script)
        self.assertIn("'2x gtceu:plastic_circuit_board'", script)
        self.assertIn("['chemical_reactor', 'large_chemical_reactor']", script)
        for material in ("polyethylene", "polyvinyl_chloride", "polybenzimidazole",
                         "polytetrafluoroethylene"):
            self.assertIn(material, script)
            self.assertIn("`2x #forge:plates/${plastic}`", script)

    def test_the_quests_put_the_slate_in_the_bare_board(self):
        wanted = {("mv", "good_circuit"): ("assembler", "two"), ("blood", "slate_line"): ("assembler", "two"),
                  ("lv", "chem"): ("reactor takes none",)}
        for (key, name), parts in wanted.items():
            module = importlib.import_module(f"chapters.{key}")
            text = " ".join(next(q for q in module.QUESTS if q["key"] == name)["text"])
            self.assertNotIn("by hand", text)
            self.assertNotIn("your hands", text)
            for part in parts:
                self.assertIn(part, text)

    def test_diodes_come_from_junctions_and_from_wafers(self):
        scripts = server_scripts()
        script = scripts["electronics.js"]
        removed = re.search(r"\[((?:\s*'diode_[a-z_]+',?)+)\s*\]\s*\.forEach\(name => event\.remove", script)
        self.assertIsNotNone(removed, "the list of removed diode recipes moved")
        # E1: the two stock wafer recipes stay, so they need no junction and no gallium arsenide.
        self.assertEqual(re.findall(r"'(diode_[a-z_]+)'", removed.group(1)),
                         ["diode_glass", "diode_glass_annealed", "diode_polyethylene", "diode_polyethylene_annealed"])
        # E2: a pile makes four junctions for 4000 mana, and the pool is the only place that names the dust.
        pool = re.search(r"type: 'botania:mana_infusion',(.*?)\}\)\.id\('odd:botania/doped_junction'\)", script, re.S)
        self.assertIsNotNone(pool, "the mana pool recipe moved")
        self.assertIn("input: { tag: 'forge:small_dusts/gallium_arsenide' }", pool.group(1))
        self.assertIn("output: { item: 'odd:doped_junction', count: 4 }", pool.group(1))
        self.assertRegex(pool.group(1), r"mana: 4000\s*$")
        self.assertEqual([name for name, text in scripts.items() if "gallium_arsenide" in text], ["electronics.js"])
        self.assertEqual(script.count("gallium_arsenide"), 1)
        # Keeps: each junction recipe still takes one junction, with its own wire and fluid.
        self.assertIn("'odd:doped_junction'", script.split("const diode =")[1])
        for call in ("diode('diode_glass', 'copper', 'glass', 1)",
                     "diode('diode_glass_annealed', 'annealed_copper', 'glass', 2)",
                     "diode('diode_polyethylene', 'copper', 'polyethylene', 2)",
                     "diode('diode_polyethylene_annealed', 'annealed_copper', 'polyethylene', 4)"):
            self.assertIn(call, script)
        # Keeps: the pocket anchor still takes doped junctions.
        self.assertIn("odd:doped_junction", scripts["extended_crafting.js"])

    def test_the_quests_name_both_diode_routes(self):
        from chapters import electronics, lv, mv
        text = {entry["key"]: " ".join(entry["text"]) for module in (electronics, lv, mv) for entry in module.QUESTS}
        for key, words in (("junction", "4000 mana"), ("junction", "four junctions"), ("diodes", "silicon wafer"),
                           ("junction", "without any mana")):
            self.assertIn(words, text[key])
        for key, words in text.items():
            self.assertNotIn("every one of them now has a little mana", words, key)

    def test_the_tesla_coil_needs_a_magnetic_steel_rod_from_a_storm(self):
        scripts = server_scripts()
        # E1: the mod's own grid, with the andesite alloy in the middle swapped for the rod.
        coil = re.search(r"event\.remove\(\{ id: 'createaddition:mechanical_crafting/tesla_coil' \}\)(.*?)"
                         r"\.id\('createaddition:mechanical_crafting/tesla_coil'\)", scripts["create.js"], re.S)
        self.assertIsNotNone(coil, "the Tesla coil recipe moved")
        text = coil.group(1)
        self.assertIn("pattern: ['SSS', ' A ', 'CBC', 'PEP']", text)
        for key, ingredient in (("A", "item: 'gtceu:magnetic_steel_rod'"), ("C", "item: 'createaddition:capacitor'"),
                                ("P", "tag: 'forge:plates/brass'"), ("B", "item: 'create:brass_casing'"),
                                ("S", "item: 'createaddition:copper_spool'"), ("E", "item: 'create:electron_tube'")):
            self.assertIn(f"{key}: {{ {ingredient} }}", text)
        self.assertNotIn("andesite_alloy", text)
        self.assertIn("result: { item: 'createaddition:tesla_coil' }", text)
        # E3: the coil quest waits for the storm quest, and says why.
        from chapters import odd2
        quests = {entry["key"]: entry for entry in odd2.QUESTS}
        self.assertIn("storm_steel", quests["tesla_steel"]["after"])
        words = " ".join(quests["tesla_steel"]["text"])
        self.assertIn("magnetic steel rod", words)
        self.assertIn("storm", words)
        # Keeps: the supply quest still takes either route, and the coil still magnetizes for 8000 FE.
        self.assertEqual(set(quests["magnet_supply"]["after"]), {"storm_steel", "tesla_steel"})
        self.assertTrue(quests["magnet_supply"]["any_of"])
        lychee_script = scripts["lychee.js"]
        self.assertRegex(lychee_script, r"input: \{ item: 'gtceu:steel_rod', count: 1 \},\s*"
                                        r"result: \{ item: 'gtceu:magnetic_steel_rod', count: 1 \},\s*energy: 8000,")
        self.assertIn("max_repeats: { min: 16, max: 16 }", lychee_script)
        self.assertIn("strike('charged_certus'", lychee_script)
        self.assertIn("strike('magnetic_steel_rod'", lychee_script)

    def test_the_coil_still_charges_certus_and_the_supply_quest_still_takes_32_rods(self):
        # Keeps: no script removes the mod's own recipe that charges certus quartz in the coil.
        for name, script in server_scripts().items():
            self.assertNotIn("compat/ae2/charged_certus_quartz", script, name)
        # Keeps: "A Supply of Magnets" asks for 32 magnetic steel rods and takes either route.
        from chapters import odd2
        supply = {entry["key"]: entry for entry in odd2.QUESTS}["magnet_supply"]
        self.assertEqual(supply["tasks"], [item("gtceu:magnetic_steel_rod", 32)])

    @staticmethod
    def shaped_recipe(script, head, id_name):
        """Returns the ingredient table of the shaped recipe that opens with head and ends with .id(id_name)."""
        found = re.search(re.escape(head) + r" \{(.*?)\}\)\.id\(" + id_name + r"\)", script, re.S)
        if found is None:
            raise AssertionError(f"the recipe {id_name} moved")
        return found.group(1)

    def test_a_pattern_provider_takes_a_facade(self):
        # E1: the mod's own grid with the gap in the middle filled by a facade, and the old recipe removed first.
        script = server_scripts()["ae2.js"]
        self.assertIn("const providerRecipe = 'ae2:network/blocks/pattern_providers_interface'", script)
        self.assertIn("event.remove({ id: providerRecipe })", script)
        head = "event.shaped('ae2:pattern_provider', ['aba', 'cfd', 'aga'],"
        table = self.shaped_recipe(script, head, "providerRecipe")
        for key, ingredient in (("a", "#forge:ingots/iron"), ("b", "minecraft:crafting_table"),
                                ("c", "ae2:annihilation_core"), ("d", "ae2:formation_core"),
                                ("f", "ae2:facade"), ("g", "odd:pyrolyse_oven_liner")):
            self.assertIn(f"{key}: '{ingredient}'", table)

    def test_the_four_gregtech_machine_gates_count_their_recipe_types(self):
        from checks import forms
        expected = {
            "steam forge hammer": "gtceu:forge_hammer",
            "steam rock crusher": "gtceu:rock_breaker",
            "coke oven": "gtceu:coke_oven",
            "pyrolyse oven": "gtceu:pyrolyse_oven",
        }
        for form, recipe_type in expected.items():
            self.assertEqual(forms.GREGTECH_MACHINES[form], {recipe_type})

        self.assertEqual(factory.REST["ae2:pattern_provider"], 16)
        self.assertEqual(factory.REST["gtceu:mv_buffer"], 12)

    def test_the_four_gregtech_machine_recipes_have_no_grid_bypass(self):
        script = server_scripts()["steam_machines.js"]
        for recipe in ("gtceu.rock_breaker", "gtceu.forge_hammer", "gtceu.coke_oven", "gtceu.pyrolyse_oven"):
            self.assertIn(f"event.recipes.{recipe}", script)
        self.assertIn("event.remove({ output: 'odd:crushed_rock' })", script)
        self.assertIn("event.remove({ output: 'odd:coke_oven_coke' })", script)
        self.assertIn("event.remove({ output: 'odd:forged_steel_plate' })", script)
        create = server_scripts()["create.js"]
        self.assertIn("'SPPPPG'", create)
        self.assertIn("G: { item: 'odd:forged_steel_plate' }", create)
        self.assertIn("'gtceu:charcoal_dust', 'gtceu:iron_plate'", script)
        self.assertNotIn("itemOutputs('gtceu:charcoal_dust')", script)

    def test_the_four_gregtech_machine_gates_order_the_quest_items(self):
        from chapters import ae2, mv, steam
        quests = {entry["key"]: entry for entry in steam.QUESTS}
        self.assertEqual(quests["forge_hammer"]["after"], ["coke_oven", "rock_crusher", "steel", "odd2/diamonds"])
        mv_quests = {entry["key"]: entry for entry in mv.QUESTS}
        self.assertEqual(
            mv_quests["pyrolyse_oven"]["after"],
            ["mv_power", "mv_motor", "mv_pump", "miniature/thermal_core", "plunger", "etched_rod"],
        )
        self.assertEqual(mv_quests["pyrolyse_liner"]["after"], ["pyrolyse_oven", "etched_rod"])
        ae2_quests = {entry["key"]: entry for entry in ae2.QUESTS}
        for key in ("assembler", "autocraft"):
            self.assertIn("mv/pyrolyse_liner", ae2_quests[key]["after"])

    def test_a_wall_takes_a_facade_cover(self):
        # E2: eight walls, a facade cover in the middle of the polished deepslate.
        script = server_scripts()["compact_crafting.js"]
        self.assertIn("const wallRecipe = 'compactmachines:wall'", script)
        self.assertIn("event.remove({ id: wallRecipe })", script)
        head = "event.shaped('8x compactmachines:wall', ['DDD', 'DFD', 'DDD'],"
        table = self.shaped_recipe(script, head, "wallRecipe")
        self.assertIn("D: 'minecraft:polished_deepslate'", table)
        self.assertIn("F: 'gtceu:facade_cover'", table)

    def test_the_facade_crafts_and_the_cable_form_of_the_provider_stay(self):
        # Keeps: no script removes the facade crafts, so facades still come out of a grid, and the cable form of
        # the provider still converts to the block form.
        for name, script in server_scripts().items():
            self.assertNotIn("pattern_providers_interface_alt", script, name)
            for crafted in ("ae2:special/facade", "gtceu:crafting/facade_cover"):
                self.assertNotIn(crafted, script, name)
            for facade in ("ae2:facade'", "gtceu:facade_cover'"):
                self.assertNotRegex(script, r"remove\(\{[^}]*" + re.escape(facade), name)

    def test_the_export_keeps_the_cable_form_conversion_of_the_provider(self):
        folder = os.path.join(os.path.dirname(HERE), exports.EXPORT_DIR)
        if os.path.exists(os.path.join(folder, "recipes.json")):
            shipped = exports.load_exports(os.path.dirname(HERE))
            shipped.load_recipes()
            self.assertIn("ae2:network/blocks/pattern_providers_interface_part",
                          {entry["id"] for entry in shipped.recipes})

    def test_only_the_provider_and_the_wall_take_a_facade_or_a_cover(self):
        # Keeps: every MV machine recipe stays as it is, with its core and no new cover. Each facade item may
        # appear once in all the server scripts, and the two tests above show that the one place is its recipe.
        scripts = server_scripts()
        for ingredient, owner in (("ae2:facade", "ae2.js"), ("gtceu:facade_cover", "compact_crafting.js")):
            quoted = re.compile("['\"]" + re.escape(ingredient) + "['\"]")
            seen = {name: len(quoted.findall(script)) for name, script in scripts.items()}
            self.assertEqual({name: count for name, count in seen.items() if count}, {owner: 1}, ingredient)

    def test_the_pack_check_knows_both_facade_crafts_and_needs_a_block_for_each(self):
        from checks import ae2, recipes, world
        actions = {name: (inputs, outputs) for name, inputs, outputs in [*ae2.ACTIONS, *world.ACTIONS]}
        self.assertEqual(actions["making AE2 facades"],
                         (["minecraft:cobblestone", "4 ae2:cable_anchor"], ["4 ae2:facade"]))
        self.assertEqual(actions["making GregTech facade covers"],
                         (["#forge:plates/iron", "minecraft:cobblestone"], ["6 gtceu:facade_cover"]))
        # The two recipes have no JSON, so the actions stand in for them.
        self.assertLessEqual({"ae2:facade", "gtceu:crafting_facade_cover"}, recipes.IGNORED)

    def test_the_ae2_gear_quest_teaches_facades_and_gates_what_needs_them(self):
        from chapters import ae2
        quests = {entry["key"]: entry for entry in ae2.QUESTS}
        facades = quests["facades"]
        self.assertEqual((facades["shape"], facades["tasks"], facades["after"]),
                         ("gear", [item("ae2:facade", 4)], ["patterns"]))
        words = " ".join(facades["text"])
        for part in ("cable anchor on each of its four sides", "pattern provider takes one", "molecular assembler",
                     "hides the cable behind that block's look"):
            self.assertIn(part, words)
        for key in ("assembler", "autocraft"):
            self.assertIn("facades", quests[key]["after"], key)

    def test_the_pocket_gear_quest_teaches_facade_covers_and_gates_the_walls(self):
        from chapters import pocket
        quests = {entry["key"]: entry for entry in pocket.QUESTS}
        covers = quests["facade_covers"]
        self.assertEqual((covers["shape"], covers["tasks"], covers["after"]),
                         ("gear", [item("gtceu:facade_cover", 4)], ["anchor"]))
        words = " ".join(covers["text"])
        for part in ("iron plate and any full block", "Each 8 walls take one", "molecular assembler",
                     "mechanical crafters", "side of a GregTech machine"):
            self.assertIn(part, words)
        self.assertIn("facade_covers", quests["walls"]["after"])
        self.assertIn("polished deepslate and one facade cover", " ".join(quests["walls"]["text"]))

    def guide(self, name):
        """Returns the module of a mod guide chapter and its quests by key."""
        module = importlib.import_module(f"chapters.guide_{name}")
        return module, {entry["key"]: entry for entry in module.QUESTS}

    def asked(self, quests):
        return [task["item"] for entry in quests.values() for task in entry["tasks"] if task["type"] == "item"]

    def test_the_create_guide_opens_after_the_water_wheel_and_teaches_nine_parts(self):
        module, quests = self.guide("create")
        self.assertEqual((module.TITLE, module.GROUP), ("Create", "guides"))
        self.assertEqual(book.GROUPS[book.GROUPS.index(("milestone2", "The Main Line: High Voltage")) + 1][0], "guides")
        self.assertIn("guide_create", book.CHAPTERS)
        steam_waits = {name for entry in quests.values() for name in entry["after"] if name.startswith("steam/")}
        self.assertEqual(steam_waits, {"steam/water_wheel", "steam/precision", "steam/crafters"})
        self.assertEqual(quests["gearbox"]["after"], ["steam/water_wheel"])
        self.assertEqual(quests["belt"]["after"], ["steam/water_wheel"])
        self.assertLessEqual({"create:gearbox", "create:stressometer", "create:belt_connector",
                              "create:andesite_funnel", "create:brass_tunnel", "create:mechanical_arm",
                              "create:mechanical_pump", "create:fluid_pipe", "create:mechanical_bearing",
                              "create:super_glue", "create:mechanical_drill"}, set(self.asked(quests)))
        for entry in quests.values():
            self.assertTrue(entry["text"], entry["key"])

    def test_the_create_guide_asks_for_nothing_the_steam_age_asks_for_and_waits_for_what_it_needs(self):
        _, quests = self.guide("create")
        from chapters import steam
        self.assertEqual(set(self.asked(quests)) & set(self.asked({e["key"]: e for e in steam.QUESTS})), set())
        # The arm is made from a precision mechanism and a brass casing, which the Steam Age asks for.
        self.assertLessEqual({"steam/precision", "steam/crafters"}, set(quests["arm"]["after"]))

    def test_the_turtle_guide_opens_after_the_turtle_and_names_ten_programs_with_their_quests(self):
        module, quests = self.guide("turtles")
        self.assertEqual((module.TITLE, quests["tools"]["after"][0]), ("Turtles", "miniature/turtle"))
        self.assertEqual(self.asked(quests), ["minecraft:diamond_pickaxe", "computercraft:disk_drive",
                                              "computercraft:disk"])
        self.assertIn("edit", " ".join(quests["edit"]["text"]))
        self.assertIn("disk/", " ".join(quests["disk"]["text"]))
        words = " ".join(quests["programs"]["text"])
        setups = {"field": ("miniature", "automate"), "frames": ("miniature", "automate"),
                  "tend": ("odd2", "kiln_line"), "dip": ("odd2", "pool_line"), "blast": ("odd2", "clad_line"),
                  "diamonds": ("odd2", "diamond_turtle"), "strike": ("odd2", "storm_farm"),
                  "certus": ("ae2", "charged_turtle"), "runes": ("botania", "rune_turtle"),
                  "latex": ("steam", "latex_turtle")}
        self.assertEqual(len(setups), 10)
        for program, (chapter, key) in setups.items():
            owner = importlib.import_module(f"chapters.{chapter}")
            found = [entry for entry in owner.QUESTS if entry["key"] == key]
            self.assertEqual(len(found), 1, program)
            self.assertRegex(words, rf"\b{program}\b")
            self.assertIn(found[0]["title"], words, program)
            self.assertIn(owner.TITLE, words, program)

    def test_the_storage_guide_opens_after_the_drawers_and_asks_for_the_upgrades_and_filters(self):
        module, quests = self.guide("storage")
        self.assertEqual((module.TITLE, quests["compacting"]["after"][0]), ("Storage and Tables", "sifting/drawers"))
        self.assertLessEqual({"functionalstorage:compacting_drawer", "functionalstorage:void_upgrade",
                              "functionalstorage:pusher_upgrade", "functionalstorage:puller_upgrade",
                              "functionalstorage:fluid_1", "toms_storage:ts.inventory_cable_connector_filtered",
                              "toms_storage:ts.item_filter", "toms_storage:ts.level_emitter"},
                             set(self.asked(quests)))
        self.assertIn("flint", " ".join(quests["void"]["text"]))

    def test_the_storage_guide_names_the_four_tables_and_the_quests_for_the_big_ones(self):
        _, quests = self.guide("storage")
        from chapters import odd2
        words = " ".join(quests["tables"]["text"])
        titles = {entry["key"]: entry["title"] for entry in odd2.QUESTS}
        for tier, table in (("LV", "basic"), ("MV", "advanced"), ("EV", "elite"), ("LuV", "ultimate")):
            self.assertRegex(words, rf"The {table} table, \dx\d, belongs to {tier}\.")
        for key in ("extended", "advanced_table"):
            self.assertIn(titles[key], words)

    def test_the_storage_guide_asks_for_nothing_that_the_main_line_asks_for(self):
        _, quests = self.guide("storage")
        # The main line quests keep the drawers, upgrades and tables that this guide does not repeat.
        main = set()
        for key in ("steam", "sifting", "lv", "mv", "odd2"):
            module = importlib.import_module(f"chapters.{key}")
            main |= set(self.asked({entry["key"]: entry for entry in module.QUESTS}))
        self.assertEqual(set(self.asked(quests)) & main, set())

    def test_the_quests_that_exist_keep_their_chapter_and_their_key_so_progress_stays(self):
        kept = (("steam", "water_wheel", "062B6EADDBCF3508"), ("miniature", "turtle", "7CEE3C7926847FDA"),
                ("sifting", "drawers", "360D6108353546B3"), ("odd2", "advanced_table", "62E8EA65021B70F1"))
        for chapter, key, number in kept:
            module = importlib.import_module(f"chapters.{chapter}")
            self.assertIn(key, [entry["key"] for entry in module.QUESTS])
            self.assertEqual(gen_quests.qid(chapter, key), number)

    def test_generated_ids_fit_in_a_signed_number(self):
        for number in range(200):
            self.assertLess(int(gen_quests.qid("chapter", str(number)), 16), 2 ** 63)


class GeneratorTest(unittest.TestCase):
    """Runs the generator on made-up chapters in a temporary repository."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.saved = gen_quests.book, gen_quests.load_exports, gen_quests.importlib, gen_quests.prices, shop.SHOP
        self.coin, self.icons = shop.MV_COIN, shop.HEADING_ICONS
        shop.HEADING_ICONS = {"Raw Materials": "a:hammer"}
        self.modules = {
            "one": types.SimpleNamespace(TITLE="One", ICON="a:dirt", GROUP="first", QUESTS=[
                quest("start", "Start", 0, 0, [item("a:dirt", 8, consume=True), fluid("a:water", 500), check()],
                      rewards=[reward("a:stone", 2), command("/say hi {p}")], repeat=True, cooldown=60,
                      choice=[reward("a:stone", 3), reward("a:dirt")]),
                quest("other", "Other", 2, 0, check(), text="T")]),
            "two": types.SimpleNamespace(TITLE="Two", ICON="a:dirt", GROUP="second", QUESTS=[
                quest("next", 'The "next" one', 1, 0.5, check(), after=["one/start"], icon="a:hammer", hidden=True,
                      text="T"),
                quest("either", "Either", 3, 0, check(), text="T", after=["one/start", "one/other"], any_of=True,
                      subtitle="Sub", shape="gear", size=2, optional=True)]),
        }
        gen_quests.book = types.SimpleNamespace(
            GROUPS=[("first", "First"), ("second", "Second"), ("shop", "Shop")], CHAPTERS=["one", "two"],
            BOOK_ICON="a:dirt", BOOK="{ }\n")
        gen_quests.load_exports = lambda root: fake_exports()
        gen_quests.prices = types.SimpleNamespace(
            Prices=Prices, item_costs=lambda exports: {"a:stone": 1, "a:dirt": 2},
            coin_chain=lambda root, through=None: [("a:stone", 1)])
        shop.SHOP = [("lv", "Shop", "a:stone", {"Raw Materials": [("a:dirt", 4, "Dirt")]})]
        shop.MV_COIN = "a:stone"
        gen_quests.importlib = types.SimpleNamespace(import_module=lambda name: self.modules[name.split(".")[1]])
        self.addCleanup(self.restore)

    def restore(self):
        gen_quests.book, gen_quests.load_exports, gen_quests.importlib, gen_quests.prices, shop.SHOP = self.saved
        shop.MV_COIN, shop.HEADING_ICONS = self.coin, self.icons

    def run_generator(self):
        real = os.listdir
        def listdir(path):
            if path.startswith(HERE):
                return ["one.py", "two.py"]
            return real(path)
        os.listdir = listdir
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
        stall = self.read("chapters/shop_lv.snbt")
        buy = stall["quests"][1]
        self.assertEqual((stall["progression_mode"], buy["dependencies"]), ("linear", [first["id"]]))
        self.assertEqual((buy["rewards"][0]["team_reward"], buy["tasks"][0]["consume_items"]), (True, True))

    def test_writes_nothing_for_a_part_that_no_shop_sells(self):
        self.modules["one"].QUESTS.append(quest("emitter", "MV Emitter", 4, 0, item("gtceu:mv_emitter"), text="T"))
        gen_quests.load_exports = lambda root: types.SimpleNamespace(**dict(vars(fake_exports()), items={
            "a:dirt", "a:stone", "a:hammer", "gtceu:mv_emitter"}))
        code, output = self.run_generator()
        self.assertEqual(code, 1)
        self.assertIn('one/emitter ("MV Emitter"): asks for gtceu:mv_emitter, which no shop sells', output)
        self.assertFalse(os.path.exists(os.path.join(self.root, "config")))
        sold = [("a:dirt", 4, "Dirt"), ("gtceu:mv_emitter", 1, "Emitter")]
        shop.SHOP = [("lv", "Shop", "a:stone", {"Raw Materials": sold})]
        gen_quests.prices.item_costs = lambda exports: {"a:stone": 1, "a:dirt": 2, "gtceu:mv_emitter": 9}
        self.assertEqual(self.run_generator()[0], 0)

    def test_writes_routes_and_choices(self):
        self.assertEqual(self.run_generator()[0], 0)
        either = self.read("chapters/two.snbt")["quests"][1]
        self.assertEqual([either[name] for name in ("dependency_requirement", "subtitle", "shape", "size", "optional")],
                         ["one_completed", "Sub", "gear", 2, True])
        picked = self.read("chapters/one.snbt")["quests"][0]["rewards"][-1]
        counts = [given["count"] for given in picked["table_data"]["rewards"]]
        self.assertEqual((picked["type"], counts), ("choice", [3, 1]))
        # The reward keeps its ID when the coins before it change.
        self.assertEqual(picked["id"], gen_quests.qid("one", "start", "choice", "0"))

    def test_writes_nothing_when_something_is_wrong(self):
        quests = self.modules["one"].QUESTS
        for bad, text in ((quest("x", "X", 0, 0, item("a:no")), "unknown item"),
                          (quest("x", "X", 0, 0, fluid("a:no")), "unknown fluid"),
                          (quest("x", "X", 0, 0, check(), after=["two/no"]), "unknown dependency"),
                          (quest("x", "X", 0, 0, check(), after=["x"]), "depends on itself"),
                          (quest("start", "X", 0, 0, check()), "used twice"),
                          (quest("x", "X", 9, 9, check()), "teaches nothing"),
                          (quest("x", "X", 0, 0.5, check()), "covers start"),
                          (quest("x", "X", 9, 9, check(), after=["start"], any_of=True), "choice of routes"),
                          (quest("x", "X", 9, 9, check(), shape="blob"), "unknown shape"),
                          (quest("x", "X", 9, 9, check(), choice=[reward("a:dirt")]), "choice of one"),
                          (quest("x", "X\u2014", 9, 9, check(), text="T"), "non-ASCII")):
            with self.subTest(text):
                self.modules["one"].QUESTS = quests + [bad]
                code, output = self.run_generator()
                self.assertEqual(code, 1)
                self.assertIn(text, output)
                self.assertFalse(os.path.exists(os.path.join(self.root, "config")))

    def test_refuses_a_layout_that_breaks_a_rule(self):
        quests = self.modules["one"].QUESTS
        for bad, text, direction in (
                (gate("big", "Big", 0, 1.2, check(), text="T"), "one/big: covers start at drawn size", "right"),
                (quest("far", "Far", 4, 0, check(), after=["start"], text="T"),
                 "one/far: the line from start runs under other", "right"),
                (quest("back", "Back", -3, 0, check(), after=["one/start"], text="T"),
                 "one/back: stands left of or level with start", "right"),
                (quest("up", "Up", 5, -2, check(), after=["start"], text="T"),
                 "one/up: stands above or level with start", "down")):
            with self.subTest(text):
                self.modules["one"].QUESTS = quests + [bad]
                self.modules["one"].DIRECTION = direction
                code, output = self.run_generator()
                self.assertEqual(code, 1)
                self.assertIn(text, output)
                self.assertFalse(os.path.exists(os.path.join(self.root, "config")))

    def test_a_hidden_prerequisite_line_may_pass_under_another_quest(self):
        self.modules["one"].QUESTS = [
            quest("start", "Start", 0, 0, check(), text="T"),
            quest("middle", "Middle", 2, 2, check(), text="T"),
            quest("hidden", "Hidden", 4, 4, check(), after=["start"], text="T", hide_lines=True),
        ]
        modules = {"one": self.modules["one"]}
        self.assertEqual(list(layout.layout_problems(modules)), [])

    def test_refuses_lines_that_cross_unless_the_book_hides_them(self):
        crossing = [quest("a", "A", 0, 4, check(), text="T"), quest("b", "B", 0, 6, check(), text="T"),
                    quest("c", "C", 4, 6, check(), after=["a"], text="T"),
                    quest("d", "D", 4, 4, check(), after=["b"], text="T")]
        self.modules["one"].QUESTS += crossing
        code, output = self.run_generator()
        self.assertEqual(code, 1)
        self.assertIn("one/", output)
        self.assertIn("the line from a crosses the line from b to d", output)
        self.assertFalse(os.path.exists(os.path.join(self.root, "config")))
        # The lines into a quest that hides them do not count, but the quest keeps its prerequisite.
        crossing[3]["hide_lines"] = True
        self.assertEqual(self.run_generator()[0], 0)
        self.assertEqual(self.read("chapters/one.snbt")["quests"][-1]["hide_dependency_lines"], True)

    def test_lines_that_meet_in_a_quest_do_not_cross(self):
        self.modules["one"].QUESTS += [quest("a", "A", 4, 2, check(), after=["start"], text="T"),
                                       quest("b", "B", 4, -2, check(), after=["start"], text="T")]
        self.assertEqual(self.run_generator()[0], 0)

    def test_the_real_chapters_keep_the_layout_rules(self):
        modules = {key: importlib.import_module(f"chapters.{key}") for key in book.CHAPTERS}
        self.assertEqual(list(layout.layout_problems(modules)), [])
        self.assertEqual(modules["electronics"].DIRECTION, "down")


class CostTest(unittest.TestCase):
    def test_takes_the_cheapest_recipe(self):
        priced = [("dear", 0, [need("a:ore", amount=3)], "a:plate", 1),
                  ("cheap", 0.5, [need("a:ore", amount=2)], "a:plate", 2)]
        self.assertEqual(costs.costs({"a:ore": 1}, priced)[0]["a:plate"], 1.25)

    def test_an_item_without_a_raw_value_has_no_cost(self):
        self.assertNotIn("a:plate", costs.costs({}, [("press", 0, [need("a:ore", amount=1)], "a:plate", 1)])[0])

    def test_a_recipe_that_makes_its_own_input_is_an_error(self):
        priced = [("copy", 0, [need("a:gem", amount=1)], "a:gem2", 2),
                  ("back", 0, [need("a:gem2", amount=1)], "a:gem", 1),
                  ("dig", 0, [need("a:ore", amount=1)], "a:gem", 1)]
        with self.assertRaisesRegex(ValueError, "a:gem"):
            costs.costs({"a:ore": 1}, priced)

    def test_exports_and_prices_do_not_depend_on_the_order_of_a_boot(self):
        boots = [[{"id": "b", "n": 1}, {"id": "a", "n": 2}], [{"n": 2, "id": "a"}, {"n": 1, "id": "b"}]]
        self.assertEqual(*(json.dumps(exports.in_order(boot)) for boot in boots))
        # The two differ by less than 0.1%, so the first one wins.
        ore = [need("a:ore", amount=1)]
        priced = [("b", 0, ore, "a:part", 1), ("a", 0.0001, ore, "a:part", 1)]
        self.assertEqual(costs.costs({"a:ore": 1}, priced), costs.costs({"a:ore": 1}, priced[::-1]))


COINS = [("a:small", 1), ("a:middle", 10), ("a:big", 100)]


class PriceTest(unittest.TestCase):
    def setUp(self):
        self.prices = Prices({"a:small": 1, "a:middle": 10, "a:big": 100, "a:gem": 7, "a:hull": 101}, COINS)

    def test_a_price_is_one_and_a_half_times_the_value_rounded_up(self):
        self.assertEqual(self.prices.price("a:gem", 1), [("a:middle", 1), ("a:small", 1)])
        self.assertEqual(self.prices.price("a:hull", 1), [("a:big", 1), ("a:middle", 6)])

    def test_a_reward_is_a_quarter_of_the_value_rounded_down(self):
        self.assertEqual(self.prices.reward([("a:gem", 5)]), [("a:small", 8)])
        self.assertEqual(self.prices.reward([("a:gem", 1)]), [("a:small", 1)])

    def test_a_price_and_a_reward_stay_below_the_top_coin(self):
        # A player who has not reached the tier of a coin holds none of it.
        self.assertEqual(self.prices.price("a:hull", 1, top="a:middle"), [("a:middle", 15), ("a:small", 2)])
        self.assertEqual(self.prices.reward([("a:hull", 10)], top="a:middle"), [("a:middle", 25), ("a:small", 2)])
        self.assertEqual(self.prices.reward([("a:hull", 10)]), [("a:big", 2), ("a:middle", 5)])

    def test_reports_a_coin_that_costs_too_much_to_mint(self):
        self.assertEqual(list(self.prices.problems()), [])
        dear = Prices({"a:small": 1, "a:middle": 12}, COINS)
        self.assertIn("a:middle", next(dear.problems()))

    def test_a_price_covers_the_cheapest_way_to_mint_it(self):
        # The middle coin is cheap here, so a player would pay with that one.
        cheap = Prices({"a:small": 1, "a:middle": 9, "a:gem": 60}, COINS)
        paid = sum(dict(COINS)[coin] * count for coin, count in cheap.price("a:gem", 1))
        self.assertGreaterEqual(paid / 10 * 9, 60 * 1.5)

    def test_item_costs_include_ev_and_keep_earlier_tier_costs(self):
        exports = types.SimpleNamespace(load_recipes=lambda: None)
        tiers = [
            ({"ev_only": 30, "shared": 30}, {}),
            ({"hv_only": 20, "shared": 20}, {}),
            ({"mv_only": 10, "shared": 10}, {}),
        ]
        with mock.patch("prices.Reach", return_value=object()), mock.patch(
                "prices.cheapest", side_effect=tiers) as cheapest:
            found = prices.item_costs(exports)

        self.assertEqual(found, {"ev_only": 30, "hv_only": 20, "mv_only": 10, "shared": 10})
        self.assertEqual([call.args[2:] for call in cheapest.call_args_list],
                         [(prices.TOO_LATE_EV,), (prices.TOO_LATE_HV,), ()])

    def test_ev_prices_stop_at_the_titanium_coin(self):
        root = os.path.dirname(HERE)
        chain = prices.coin_chain(root, "odd:titanium_coin")
        self.assertEqual(chain[-1], ("odd:titanium_coin", 10000))
        self.assertNotIn(("odd:tungsten_steel_coin", 100000), chain)


def rule(name, wants, makes):
    return Rule(name, [need(want) for want in wants], [(makes, 1)])


COIL_START = ("a:lightning_rod", "a:rod", "a:plate", "@run:gtceu:polarizer:1")
HV_POLARIZER = "@run:gtceu:polarizer:3"


def coil_rules():
    return [rule("createaddition:crafting/tesla_coil", [coil.ROD, "a:plate"], coil.COIL),
            rule(coil.STRIKE, ["a:lightning_rod", "a:rod"], coil.ROD),
            rule(coil.POLARIZER, [HV_POLARIZER, "a:rod"], coil.ROD),
            rule("odd:hv_polarizer", [coil.ROD], HV_POLARIZER),
            rule(coil.OWN_RECIPE, [coil.COIL, "a:rod"], coil.ROD)]


def solve_coil(rules, drop):
    return Solver([entry for entry in rules if entry.name not in drop], dict.fromkeys(COIL_START, ENDLESS))


def lost_by_a_ban(solver, keys):
    """The keys among `keys` that a player cannot reach with this solver, which has a key banned."""
    return {key for key in keys if not solver.reaches(key)}


def held_by_masks(masks, tracked, banned):
    """The keys whose essentials mask holds `banned`."""
    return {key for key in tracked if masks[key] >> tracked[banned] & 1}


class BookQuest(NamedTuple):
    """One quest of a test book: its ID, title, the items it asks for, the IDs it needs and extra fields."""
    number: str
    title: str
    keys: list
    deps: tuple = ()
    more: dict = types.MappingProxyType({})


def book_entry(spec):
    """The quest as read_quests gives it, from a tuple that BookQuest takes."""
    number, title, keys, deps, more = BookQuest(*spec)
    tasks = [{"type": "item", "item": key} for key in keys]
    return {"id": number, "title": title, "tasks": tasks, "dependencies": list(deps), **more}


def required_askers(askers, waited_for):
    """The askers that a player cannot skip and that a quest waits for (`waited_for` holds their IDs)."""
    return [other for other in askers if not other.optional and other.id in waited_for]


def lines_behind(book, name):
    """Every quest that `name` waits for along any line, even one that only a route opens."""
    found, todo = set(), [name]
    while todo:
        new = set(book[todo.pop()].after) - found
        found |= new
        todo.extend(new)
    return found


PIECES_WITHOUT_MESH = ("the quest 1. One / Iron Pieces cannot be done without a:mesh, which 1. One / Flint Mesh "
                       "asks for, and it does not come after that quest")


def gate_test_recipe(recipe_id, input_item, output_item):
    return {
        "id": recipe_id,
        "json": {
            "inputs": {"item": [{"content": {"ingredient": {"item": input_item}}}]},
            "outputs": {"item": [{"content": {"ingredient": {"item": output_item}}}]}
        }
    }


def gate_test_pack():
    recipes = [
        gate_test_recipe("gtceu:chemical_reactor/plastic_printed_circuit_board",
                         "gtceu:plastic_circuit_board", "gtceu:plastic_printed_circuit_board"),
        gate_test_recipe("gtceu:assembler/epoxy_board", "bloodmagic:infusedslate", "gtceu:epoxy_circuit_board"),
        gate_test_recipe("gtceu:chemical_reactor/epoxy_printed_circuit_board",
                         "gtceu:epoxy_circuit_board", "gtceu:epoxy_printed_circuit_board")
    ]
    recipes.extend(gate_test_recipe(f"gtceu:assembler/ev_{part}", "botania:terrasteel_ingot",
                                    f"gtceu:ev_{part}") for part in ("emitter", "sensor"))
    recipes.append(gate_test_recipe("gtceu:assembler/ev_electric_motor", "odd:ev_motor_core",
                                    "gtceu:ev_electric_motor"))
    return types.SimpleNamespace(items={"a:mesh": 1, "a:pieces": 1}, unwritten_recipes=[], recipes=recipes)


class GateTest(unittest.TestCase):
    def test_finds_the_recipe_that_goes_around_a_gate(self):
        rules = [rule("part", ["a:dirt"], "odd:part"), rule("good", ["odd:part"], "a:machine"),
                 rule("bypass", ["a:dirt"], "a:machine"), rule("idle", ["a:dirt"], "odd:idle")]
        report = gates.gate_report(rules, Solver(rules, {"a:dirt": ENDLESS}), ["odd:part", "odd:idle"])
        found = {gate: (len(makers), len(users), around) for gate, makers, users, around in report}
        self.assertEqual(found, {"odd:part": (1, 1, [("a:machine", "bypass")]), "odd:idle": (1, 0, [])})

    def test_the_coil_check_accepts_a_rod_that_only_a_strike_or_an_hv_polarizer_makes(self):
        self.assertEqual(coil.coil_problems(coil_rules(), solve_coil), [])

    def test_the_coil_check_names_every_other_way_to_make_the_rod(self):
        for cheat, wants in (("lv", ["@run:gtceu:polarizer:1", "a:rod"]), ("plate", ["a:plate"])):
            with self.subTest(cheat):
                found = coil.coil_problems(coil_rules() + [rule(f"odd:{cheat}", wants, coil.ROD)], solve_coil)
                self.assertIn(f"odd:{cheat} makes {coil.ROD}, but only a strike or an HV polarizer may", found)

    def test_the_coil_check_rejects_a_polarizer_that_an_lv_machine_can_run(self):
        # That polarizer is a way around the storm.
        rules = [entry for entry in coil_rules() if entry.name != coil.POLARIZER]
        rules.append(rule(coil.POLARIZER, ["@run:gtceu:polarizer:1", "a:rod"], coil.ROD))
        found = coil.coil_problems(rules, solve_coil)
        self.assertIn(f"{coil.POLARIZER} must need an HV polarizer or a bigger one", found)

    def test_the_coil_check_fails_when_no_strike_recipe_is_left(self):
        # Nobody can build the first coil.
        rules = [entry for entry in coil_rules() if entry.name != coil.STRIKE]
        self.assertEqual(coil.coil_problems(rules, solve_coil), [f"a player cannot reach {coil.COIL}"])


    def test_every_lv_and_mv_hull_takes_two_stone_insulators(self):
        scripts = server_scripts()
        lv, mv = scripts["chisel.js"], scripts["compact_crafting.js"]
        self.assertIn("event.remove({ id: 'gtceu:shaped/lv_machine_hull' })", lv)
        self.assertIn("event.remove({ id: 'gtceu:assembler/hull_lv' })", lv)
        self.assertIn("['PLP', 'CHC', 'I I']", lv)
        # The assembler's inputs may wrap over lines, so compare them on one line.
        self.assertIn("'gtceu:lv_machine_casing', '2x gtceu:tin_single_cable', '2x odd:stone_insulator'",
                      " ".join(lv.split()))
        self.assertIn("event.remove({ output: 'gtceu:mv_machine_hull', mod: 'gtceu' })", mv)
        # The metamorphic stone of a marimorphosis takes the place of one iron plate (#31).
        self.assertIn("['PLM', 'CHC', 'IFI']", mv)
        self.assertIn("'2x odd:stone_insulator'", mv)
        # The casing and the frame stay in every hull.
        parts = ((lv, "H: 'gtceu:lv_machine_casing'"), (mv, "H: 'gtceu:mv_machine_casing'"),
                 (mv, "F: 'odd:miniaturized_frame'"),
                 (mv, "`2x gtceu:${metal}_single_cable`, 'odd:miniaturized_frame'"))
        for text, part in parts:
            self.assertIn(part, text)

    def test_the_lv_and_mv_casing_gate_quests_teach_the_create_line(self):
        steam = {q["key"]: q for q in importlib.import_module("chapters.steam").QUESTS}
        mv = {q["key"]: q for q in importlib.import_module("chapters.mv").QUESTS}
        for casing_quest in (steam["lv_casing"], mv["mv_casing"]):
            self.assertEqual(casing_quest["shape"], "gear")
            text = " ".join(casing_quest["text"]).lower()
            for word in ("crafter", "spout", "fan", "belt", "lava"):
                self.assertIn(word, text)

    def test_the_insulator_scan_sees_every_way_to_make_it_but_the_chisel(self):
        makers = [
            "event.shaped('odd:stone_insulator', ['A'], { A: 'x' })",
            "event.stonecutting(\"odd:stone_insulator\", 'minecraft:stone')",
            "event.recipes.create.cutting('odd:stone_insulator', 'minecraft:stone')",
            "event.recipes.create.cutting(['odd:stone_insulator'], 'minecraft:stone')",
            "event.recipes.gtceu.macerator('a').itemInputs('x').itemOutputs('a', 'odd:stone_insulator')",
            "event.smelting(`odd:stone_insulator`, 'minecraft:stone')",
            "event.custom({ type: 'x', result: { item: 'odd:stone_insulator' } })",
            "const made = 'odd:stone_insulator'",
        ]
        for text in makers:
            self.assertEqual(len(insulator.stray_insulator_uses({"a.js": text})), 1, text)
        inputs = "// a stone_insulator\nevent.shaped('x', ['I'], {\n  I: 'odd:stone_insulator'\n})\n" \
                 "event.recipes.gtceu.assembler('x').itemInputs('a',\n  '2x odd:stone_insulator').itemOutputs('b')\n"
        self.assertEqual(insulator.stray_insulator_uses({"a.js": inputs}), [])
        self.assertEqual(insulator.stray_insulator_uses({"b.js": "a\nb\nevent.stonecutting('odd:stone_insulator')"}),
                         ["b.js:3: event.stonecutting('odd:stone_insulator')"])

    def test_only_a_chisel_makes_the_stone_insulator(self):
        files = insulator.insulator_files()
        self.assertIn("kubejs/server_scripts/chisel.js", files)
        self.assertEqual(insulator.stray_insulator_uses(files), [])
        groups = list(rechiseled.pack_groups())
        self.assertEqual(groups, [["minecraft:smooth_stone", "odd:stone_insulator"]])
        found = {(inputs[0], tuple(inputs[1:]), outputs[0]) for _, inputs, outputs in rechiseled.actions(groups)}
        self.assertIn(("minecraft:smooth_stone", ("!rechiseled:chisel",), "odd:stone_insulator"), found)
        self.assertIn(("minecraft:smooth_stone", ("!rechiseledcreate:mechanical_chisel", "!@rotation"),
                       "odd:stone_insulator"), found)

    def test_the_pack_has_the_chisel_mods_and_a_picture_of_the_insulator(self):
        root = os.path.dirname(HERE)
        for name in ("rechiseled", "rechiseled-create", "supermartijn642s-core-lib"):
            self.assertTrue(os.path.isfile(os.path.join(root, "mods", name + ".pw.toml")), name)
        assets = os.path.join(root, "kubejs", "assets", "odd")
        with open(os.path.join(assets, "models", "block", "stone_insulator.json"), encoding="utf-8") as file:
            model = json.load(file)
        self.assertEqual(model["textures"]["insulator"], "odd:block/stone_insulator")
        self.assertGreaterEqual(len(model["elements"]), 4)
        # Minecraft refuses a model whose display transform has a number for a scale.
        for place, transform in model["display"].items():
            for field in ("rotation", "scale", "translation"):
                self.assertIn(len(transform.get(field, [0, 0, 0])), (3,), place)
        self.assertTrue(os.path.isfile(os.path.join(assets, "textures", "block", "stone_insulator.png")))
        with open(os.path.join(root, "kubejs", "startup_scripts", "blocks.js"), encoding="utf-8") as file:
            self.assertIn(".model('odd:block/stone_insulator')", file.read())

    def test_the_quest_book_teaches_the_chisel_and_gates_the_lv_hull(self):
        lv = importlib.import_module("chapters.lv")
        quests = {q["key"]: q for q in lv.QUESTS}
        gate = quests["insulator"]
        self.assertEqual(gate["shape"], "gear")
        self.assertEqual(gate["after"], ["steam/lv_casing"])
        self.assertIn('odd:stone_insulator', json.dumps(gate["tasks"]))
        # The hull takes tin cables, so the quest for the cables comes first (#19).
        self.assertEqual(quests["hull"]["after"], ["insulator", "cable"])
        text = " ".join(gate["text"])
        for part in ("every LV and MV machine hull takes two", "chisel", "smooth stone", "mechanical chisel", "filter"):
            self.assertIn(part.lower(), text.lower())
        mv = {q["key"]: q for q in importlib.import_module("chapters.mv").QUESTS}
        self.assertIn("two stone insulators", " ".join(mv["mv_hull"]["text"]))

    def test_the_world_test_chisels_eight_smooth_stone_into_eight_insulators(self):
        sites, built = world_sites()
        commands = "\n".join(built.commands)
        self.assertIn('rechiseledcreate:mechanical_chisel[facing=up', commands)
        self.assertIn('{Filter:{id:"odd:stone_insulator",Count:1b}}', commands)
        self.assertIn('{Item:{id:"minecraft:smooth_stone",Count:8b}}', commands)
        self.assertIn(["odd:stone_insulator", "4092 101 4011", {"total": 8, "only": True}], sites.GROUND["world"])

    def test_every_field_site_lies_in_the_floor_that_the_fields_group_clears(self):
        sites, built = field_sites()
        commands = sites.placement.commands("fields", built.commands)
        self.assertIn("field_core", sites.FIELD_NAMES)
        self.assertIn("ev_motor_core", sites.FIELD_NAMES)
        self.assertIn("machine_tiny", sites.FIELD_NAMES)
        self.assertEqual(len(built.turtles), len(sites.FIELD_NAMES))
        clears = [line for line in commands.splitlines()
                  if line.startswith("fill 0 ") and line.endswith("minecraft:air")]
        self.assertEqual(len(clears), len(sites.FIELD_NAMES))
        self.assertEqual(sites.placement.AREA, "0 0 15 15")

    def test_the_ev_motor_field_site_runs_two_batches_with_five_projector_spacing(self):
        sites, built = field_sites()
        require_ev_field_batches(self, sites, built)

    def test_the_world_test_looks_six_blocks_around_an_anvil_and_three_around_the_rest(self):
        sites, _ = world_sites()
        reach = {row[0]: sites.ground_entry(*row).get("reach") for row in sites.GROUND["world"]}
        anvils = ("gtceu:steel_plate", "gtceu:crushed_\\w+_ore", "odd:carbon_sheet")
        self.assertEqual([reach.pop(item) for item in anvils], [6, 6, 6])
        self.assertEqual(set(reach.values()), {None})
        # The script uses the entry's reach, and 3 when the entry has none.
        with open(os.path.join(HERE, "test-turtles.ps1")) as file:
            script = file.read()
        self.assertIn("$reach = if ($spot.reach) { $spot.reach } else { 3 }", script)
        self.assertIn("distance=..$reach]", script)

    def test_the_world_test_forges_four_plungers_on_an_ae2_network(self):
        sites, built = world_sites()
        commands = "\n".join(built.commands)
        for part in ("ae2:interface{config:[", "ae2:crafting_card", "ae2:pattern_provider[push_direction=east]",
                     'out:{id:"odd:forged_plunger"}', 'recipe:"odd:smithing/forged_plunger"', "ae2:molecular_assembler",
                     "ae2:creative_energy_cell", "ae2:1k_crafting_storage", "ae2:item_storage_cell_1k"):
            self.assertIn(part, commands)
        # The inputs reach the chest only after the network has formed, or the interface keeps them.
        self.assertIn("schedule function odd_test:feed", commands)
        self.assertEqual(len(built.later), 3)
        wants = [chest for chest in built.chests if chest["path"] == "storage"]
        self.assertEqual([chest["wants"] for chest in wants], [[{"item": "odd:forged_plunger", "count": 4}]])

    def test_a_station_is_a_gate_when_its_recipes_hide_a_quest_item_and_the_factory_uses_it(self):
        rules = [rule("odd:smoking/part", ["a:dust", "minecraft:smoker"], "odd:part"),
                 rule("odd:machine", ["odd:part"], "a:machine")]
        kinds = {"odd:smoking/part": "minecraft:smoking", "odd:machine": "minecraft:crafting_shaped"}
        start = dict.fromkeys(("a:dust", "minecraft:smoker"), ENDLESS)

        def without(drop):
            return Solver([entry for entry in rules if entry.name not in drop], start)

        gates = stations.station_gates(without, kinds, {"a:machine"})
        found = stations.station_problems(gates, kinds, {"odd:smoking/part": 10})
        # The three stations that this tiny pack does not use are tolls, and the smoker is a gate.
        self.assertEqual(len(found), 6)
        self.assertEqual([text for text in found if "smoker" in text], [])
        # The output names the quest item that the smoker gates, and no other station.
        self.assertEqual(stations.gate_lines(gates),
                         ["smoker: a player loses 1 quest items without its recipes, such as a:machine"])

    def test_a_station_with_a_way_around_it_or_a_few_crafts_is_a_toll(self):
        rules = [rule("odd:smoking/part", ["a:dust"], "odd:part"), rule("odd:machine", ["odd:part"], "a:machine"),
                 rule("bypass", ["a:dust"], "a:machine")]
        kinds = {"odd:smoking/part": "minecraft:smoking"}

        def without(drop):
            return Solver([entry for entry in rules if entry.name not in drop], {"a:dust": ENDLESS})

        gates = stations.station_gates(without, kinds, {"a:machine"})
        found = stations.station_problems(gates, kinds, {"odd:smoking/part": 9})
        self.assertIn("without the recipes of the smoker, a player still reaches every quest item", found)
        self.assertIn("the MV factory takes 9 crafts of the pack's own recipes on the smoker, fewer than 10", found)

    def test_each_station_makes_one_part_that_a_gtceu_recipe_takes_and_nothing_else_makes(self):
        stations_js = server_scripts()["stations.js"]
        for station, part in (("campfireCooking", "carbon_slug"), ("smoking", "smoked_sawdust"),
                              ("blasting", "tempered_rod"), ("smithing", "forged_plunger")):
            self.assertIn(f"event.{station}('odd:{part}'", stations_js)
        for output in ("gtceu:resistor", "gtceu:mv_electric_motor", "gtceu:mv_electric_piston"):
            self.assertIn(f"event.remove({{ output: '{output}' }})", stations_js)
        text = " ".join(stations_js.split())
        for part in ("odd:carbon_slug'", "odd:tempered_rod'", "odd:forged_plunger'"):
            self.assertIn(part, text)
        boards = " ".join(server_scripts()["phenolic_boards.js"].split())
        self.assertIn("'2x odd:smoked_sawdust', 'bloodmagic:blankslate'", boards)
        self.assertIn("event.add(clickable, 'minecraft:campfire')", stations_js)

    def test_the_parts_of_the_stations_have_a_name_and_a_picture(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "startup_scripts", "parts.js"), encoding="utf-8") as file:
            parts = file.read()
        for part in ("carbon_slug", "smoked_sawdust", "tempered_rod", "forged_plunger"):
            self.assertIn(f"part('{part}'", parts)
            pictures = os.path.join(root, "kubejs", "assets", "odd", "textures", "item")
            self.assertTrue(os.path.isfile(os.path.join(pictures, part + ".png")))

    def test_the_parts_of_blood_magic_have_a_name_and_a_picture(self):
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "kubejs", "startup_scripts", "alchemy_parts.js"), encoding="utf-8") as file:
            parts = file.read()
        for part in ("oiled_bearing", "etched_rod", "cut_gasket"):
            self.assertIn(f"part('{part}'", parts)
            pictures = os.path.join(root, "kubejs", "assets", "odd", "textures", "item")
            self.assertTrue(os.path.isfile(os.path.join(pictures, part + ".png")))

    def assembler_inputs(self, name, recipe):
        """The item inputs of one assembler recipe of a server script, as the script writes them."""
        found = re.search(rf"assembler\('{recipe}'\)\s*\.itemInputs\((.*?)\)\s*\.itemOutputs",
                          server_scripts()[name], re.S)
        self.assertIsNotNone(found, recipe)
        return " ".join(found.group(1).split())

    def scripts_with(self, words):
        """The names of the server scripts that hold the words."""
        return [name for name, text in server_scripts().items() if words in text]

    def test_an_mv_motor_takes_a_tempered_rod_and_an_oiled_bearing_and_only_an_assembler_makes_it(self):
        # The blast furnace and the alchemy table each gate the motor, so one recipe has to take both parts (#31).
        self.assertEqual(self.assembler_inputs("stations.js", "odd:mv_electric_motor"), (
            "'2x gtceu:copper_single_cable', 'odd:sawn_aluminium_rod', 'odd:tempered_rod', "
            "'#forge:rods/magnetic_steel', '4x gtceu:cupronickel_double_wire', 'odd:oiled_bearing', "
            "'odd:separated_magnetite'"))
        self.assertEqual(self.scripts_with("'odd:mv_electric_motor'"), ["stations.js"])
        # The nine cells of the grid were all in use before the bearing, so the motor has no hand recipe.
        self.assertEqual(self.scripts_with("event.shaped('gtceu:mv_electric_motor'"), [])

    def test_an_mv_piston_takes_a_forged_plunger_and_an_etched_rod_by_hand_and_in_an_assembler(self):
        stations = server_scripts()["stations.js"]
        grid = re.search(r"event\.shapeless\('gtceu:mv_electric_piston', \[(.*?)\]\)", stations, re.S)
        self.assertIsNotNone(grid)
        for part in ("'odd:sawn_aluminium_rod'", "'odd:etched_rod'", "'odd:forged_plunger'"):
            self.assertIn(part, grid.group(1))
        inputs = self.assembler_inputs("stations.js", "odd:mv_electric_piston")
        for part in ("'odd:sawn_aluminium_rod'", "'odd:etched_rod'", "'odd:forged_plunger'"):
            self.assertIn(part, inputs)
        # Both Create and Blood Magic gate parts are needed in each piston recipe.
        self.assertNotIn("#forge:rods/aluminium", grid.group(1) + inputs)
        self.assertEqual(self.scripts_with("'odd:mv_electric_piston'"), ["stations.js"])

    def test_an_mv_pump_takes_fibre_a_gasket_and_the_brew_of_speed_and_only_an_assembler_makes_it(self):
        magic = server_scripts()["blood_magic.js"]
        self.assertIn("Item.of('botania:brew_vial', '{brewKey:\"botania:speed\"}')", magic)
        inputs = self.assembler_inputs("blood_magic.js", "odd:mv_electric_pump")
        for part in ("'2x odd:heart_valve'", "'2x odd:plant_fibre'", "'odd:cut_gasket'", "speed.weakNBT()"):
            self.assertIn(part, inputs)
        # An assembler holds nine kinds of item, and the grid has no room for the gasket and the vial.
        self.assertLessEqual(len(inputs.split(", ")), 9)
        self.assertNotIn("event.shaped('gtceu:mv_electric_pump'", magic)

    def test_every_mv_hull_takes_one_of_the_eight_metamorphic_stones_by_hand_and_in_an_assembler(self):
        scripts = server_scripts()
        hull = scripts["compact_crafting.js"]
        grid = re.search(r"event\.shaped\('gtceu:mv_machine_hull', \[([^\]]*)\], \{(.*?)\}\)", hull, re.S)
        self.assertEqual(grid.group(1).count("M"), 1)
        self.assertIn("M: '#odd:metamorphic_stones'", grid.group(2))
        self.assertRegex(hull, r"assembler\(`odd:mv_machine_hull_\$\{metal\}`\)[^;]*?'#odd:metamorphic_stones'")
        # The tag holds the kinds that a marimorphosis makes, one for each of its biomes.
        self.assertIn("event.add('odd:metamorphic_stones'", scripts["botania.js"])
        biomes = re.search(r"const biomes = \[([^\]]*)\]", scripts["botania.js"]).group(1)
        self.assertEqual(len(re.findall(r"'(\w+)'", biomes)), 8)

    def test_mv_buffers_keep_a_plain_hull_while_other_logic_machines_keep_their_core(self):
        script = server_scripts()["compact_crafting.js"]
        logic = re.search(r"logic: \[(.*?)\]", script, re.S).group(1)
        self.assertEqual(re.findall(r"'([^']+)'", logic), [
            "mv_assembler", "mv_circuit_assembler", "mv_laser_engraver", "mv_scanner", "mv_polarizer",
            "mv_electromagnetic_separator", "mv_item_collector", "mv_fisher", "mv_world_accelerator",
            "central_monitor",
        ])

    def test_a_turtle_may_click_the_brewery_which_no_hopper_fills(self):
        clickable = re.search(r"const clickable = .*?\n.*?\n", server_scripts()["botania.js"]).group(0)
        self.assertIn("'botania:brewery'", clickable)

    def test_the_quest_book_has_a_gate_for_each_station_that_teaches_hand_and_automation(self):
        lv = {q["key"]: q for q in importlib.import_module("chapters.lv").QUESTS}
        mv = {q["key"]: q for q in importlib.import_module("chapters.mv").QUESTS}
        for quests, key, part, words in (
                (lv, "slug", "odd:carbon_slug", ("campfire", "turtle", "bake")),
                (mv, "smoke", "odd:smoked_sawdust", ("smoker", "hopper")),
                (mv, "temper", "odd:tempered_rod", ("blast furnace", "hopper")),
                (mv, "plunger", "odd:forged_plunger", ("smithing table", "molecular assembler", "pattern"))):
            with self.subTest(key):
                gate = quests[key]
                self.assertEqual(gate["shape"], "gear")
                self.assertIn(part, json.dumps(gate["tasks"]))
                text = " ".join(gate["text"]).lower()
                for word in words:
                    self.assertIn(word, text)
                self.assertIn("to automate it", text)
        self.assertIn("slug", lv["circuit"]["after"])
        self.assertIn("smoke", mv["good_circuit"]["after"])
        self.assertIn("temper", mv["mv_motor"]["after"])
        self.assertIn("plunger", mv["mv_assembler"]["after"])

    def test_the_world_test_builds_a_smoker_a_blast_furnace_and_a_campfire_and_wants_their_parts(self):
        built = world_sites()[1]
        commands = "\n".join(built.commands)
        for block in ("minecraft:smoker[", "minecraft:blast_furnace[", "minecraft:campfire[lit=true]"):
            self.assertIn(block, commands)
        wanted = {want["item"] for chest in built.chests for want in chest["wants"]}
        self.assertLessEqual({"odd:smoked_sawdust", "odd:tempered_rod", "odd:carbon_slug"}, wanted)

    def test_the_world_test_runs_a_turtle_that_bakes_slugs_with_a_program_that_exists(self):
        built = world_sites()[1]
        self.assertIn("bake 4", [job for turtle in built.turtles for job in turtle["jobs"]])
        self.assertTrue(os.path.isfile(os.path.join(os.path.dirname(HERE), "kubejs", "data", "computercraft", "lua",
                                                    "rom", "programs", "turtle", "bake.lua")))

    def test_essentials_equal_what_a_ban_of_each_key_takes_away(self):
        rules = [rule("mesh", ["a:log"], "a:mesh"), rule("pieces", ["a:mesh"], "a:pieces"),
                 rule("ingot", ["a:pieces"], "a:ingot"), rule("ingot2", ["a:dust"], "a:ingot"),
                 rule("plate", ["a:ingot"], "a:plate"), rule("machine", ["a:plate", "a:mesh"], "a:machine"),
                 rule("grow", ["a:seed"], "a:crop"), rule("sow", ["a:crop"], "a:seed"),
                 rule("fruit", ["a:crop", "a:ingot"], "a:fruit")]
        start = {"a:log": ENDLESS, "a:dust": ENDLESS, "a:seed": ENDLESS}
        solver = Solver(rules, start)
        tracked = {key: number for number, key in enumerate(sorted(solver.supply))}
        masks = essentials.essentials(solver, start, tracked)
        for banned in tracked:
            with self.subTest(banned):
                lost = lost_by_a_ban(Solver(rules, start, banned=[banned]), tracked)
                self.assertEqual(held_by_masks(masks, tracked, banned), lost)

    def book(self, *quests, shop=()):
        """Quest files as read_quests gives them. A quest is (id, title, [keys], [prerequisite IDs], extra fields)."""
        groups = [{"id": "G", "title": "Main"}, {"id": "S", "title": "Shop"}]
        one = {"filename": "one", "id": "C1", "title": "1. One", "group": "G", "order_index": 0}
        shop_chapter = {"filename": "shop", "id": "C2", "title": "Shop", "group": "S", "order_index": 1}
        return {"quests/chapter_groups.snbt": {"chapter_groups": groups},
                "quests/chapters/one.snbt": {**one, "quests": [book_entry(spec) for spec in quests]},
                "quests/chapters/shop.snbt": {**shop_chapter, "quests": [book_entry(spec) for spec in shop]}}

    def order_problems(self, files):
        rules = [rule("mesh", ["a:log"], "a:mesh"), rule("pieces", ["a:mesh"], "a:pieces"),
                 rule("ingot", ["a:pieces"], "a:ingot")]
        start = {"a:log": ENDLESS, "a:dust": ENDLESS}
        return list(needs.order_problems(files, Solver(rules, start), start))

    def test_a_quest_has_to_come_after_the_quest_that_asks_for_what_it_cannot_be_done_without(self):
        # E4: the line names the quest, the item and the quest it lacks.
        mesh, pieces = ("M", "Flint Mesh", ["a:mesh"]), ("P", "Iron Pieces", ["a:pieces"])
        self.assertEqual(self.order_problems(self.book(mesh, (*pieces, ["M"]))), [])
        self.assertEqual(self.order_problems(self.book(mesh, pieces)), [PIECES_WITHOUT_MESH])
        # Behind another quest also counts, and the first thing of the chain has no prerequisite.
        ingot = ("I", "Ingot", ["a:ingot"], ["P"])
        self.assertEqual(self.order_problems(self.book(mesh, (*pieces, ["M"]), ingot)), [])
        self.assertEqual(len(self.order_problems(self.book(mesh, pieces, ingot))), 2)

    def run_check(self, files, forms=(), machine_gates=None):
        """Runs check_pack.check on a book of these quest files, and returns (exit code, printed text).
        forms are the problems that the stations and the forms of crafting would report."""
        rules = [rule("mesh", ["a:log"], "a:mesh"), rule("pieces", ["a:mesh"], "a:pieces")]
        pack = gate_test_pack()
        reach = types.SimpleNamespace(problems=[], rules=rules, no_adapter=collections.Counter())
        references = mock.Mock(problems=[], unchecked=0, failed_removals=list)
        stubs = {
            "References": mock.Mock(return_value=references),
            "read_quests": mock.Mock(return_value=files),
            "quest_problems": mock.Mock(return_value=[]),
            "coil_problems": mock.Mock(return_value=[]),
            "field_core_problems": mock.Mock(return_value=[]),
            "ev_motor_core_problems": mock.Mock(return_value=[]),
        }
        printed = io.StringIO()
        with mock.patch.multiple(pack_checks, **stubs), \
                mock.patch.object(pack_display, "machine_gate_items", return_value=machine_gates or {}), \
                mock.patch.multiple(check_pack, station_findings=mock.Mock(return_value=({}, list(forms))),
                                    read_allowlist=mock.Mock(return_value={})), \
                mock.patch.object(check_pack.world, "START", {"a:log": ENDLESS}):
            with contextlib.redirect_stdout(printed):
                return check_pack.check(pack, reach), printed.getvalue()

    def test_check_pack_reports_an_item_for_each_gregtech_machine_gate(self):
        book = self.book(("M", "Flint Mesh", ["a:mesh"]))
        code, text = self.run_check(book, machine_gates={"packer": "odd:forge_core"})
        self.assertEqual(code, 0)
        self.assertIn("GregTech machine gate evidence:\n  packer: odd:forge_core", text)

    def test_check_pack_exits_1_when_a_form_of_crafting_stops_gating(self):
        # E1 and E2 through check_pack.check: dropping the forms check or its exit 1 fails this test.
        book = self.book(("M", "Flint Mesh", ["a:mesh"]))
        problem = "the form alchemy table gates no quest item, because a player reaches them all without its recipes"
        code, text = self.run_check(book, [problem])
        self.assertEqual(code, 1)
        self.assertIn(problem, text)
        self.assertEqual(self.run_check(book)[0], 0)

    def test_check_pack_exits_1_and_names_the_quest_the_item_and_the_quest_it_lacks(self):
        # E4 through check_pack.check: unhooking order_problems or losing its exit 1 fails this test.
        mesh, pieces = ("M", "Flint Mesh", ["a:mesh"]), ("P", "Iron Pieces", ["a:pieces"])
        code, text = self.run_check(self.book(mesh, pieces))
        self.assertEqual(code, 1)
        self.assertIn(PIECES_WITHOUT_MESH, text)
        code, text = self.run_check(self.book(mesh, (*pieces, ["M"])))
        self.assertEqual(code, 0)
        self.assertIn("PASS: no problems", text)

    def test_an_optional_quest_is_never_the_quest_to_wait_for_but_can_be_the_one_that_waits(self):
        mesh = ("M", "Mesh", ["a:mesh"], [], {"optional": True})
        self.assertEqual(self.order_problems(self.book(mesh, ("P", "Pieces", ["a:pieces"]))), [])
        # An optional quest can still be the one that waits.
        waiting = self.book(("M", "Mesh", ["a:mesh"]), ("P", "Pieces", ["a:pieces"], [], {"optional": True}))
        self.assertEqual(self.order_problems(waiting),
                         ["the quest 1. One / Pieces cannot be done without a:mesh, which 1. One / Mesh asks for, "
                          "and it does not come after that quest"])

    def test_quests_that_ask_for_the_same_thing_do_not_wait_for_each_other(self):
        # Each needs the thing that the other asks for, so one of them has to be first. A quest after either is fine.
        twins = [("A", "First Mesh", ["a:mesh"]), ("B", "Second Mesh", ["a:mesh"])]
        self.assertEqual(self.order_problems(self.book(*twins)), [])
        self.assertEqual(self.order_problems(self.book(*twins, ("P", "Pieces", ["a:pieces"], ["B"]))), [])
        self.assertEqual(len(self.order_problems(self.book(*twins, ("P", "Pieces", ["a:pieces"])))), 1)

    def test_quests_that_need_each_other_in_a_loop_share_a_component(self):
        found = graph.components({1: [2], 2: [3, 4], 3: [1], 4: []})
        self.assertEqual(found[1], found[2])
        self.assertEqual(found[2], found[3])
        self.assertNotEqual(found[1], found[4])

    def test_what_a_quest_asks_for_itself_is_not_something_it_waits_for(self):
        self.assertEqual(self.order_problems(self.book(("P", "Both", ["a:pieces", "a:mesh"]))), [])

    def test_a_quest_that_opens_with_one_of_several_routes_only_waits_for_what_all_routes_wait_for(self):
        mesh, route, other = ("M", "Mesh", ["a:mesh"]), ("R", "Route", ["a:dust"], ["M"]), ("S", "Other", ["a:dust"])
        either = ("E", "Either", ["a:pieces"], ["R", "S"], {"dependency_requirement": "one_completed"})
        self.assertEqual(len(self.order_problems(self.book(mesh, route, other, either))), 1)
        self.assertEqual(self.order_problems(self.book(mesh, route, (*other, ["M"]), either)), [])

    def test_the_shop_chapters_are_left_out(self):
        files = self.book(("M", "Mesh", ["a:mesh"]), shop=[("B", "Buy", ["a:pieces"])])
        self.assertEqual(self.order_problems(files), [])

    def real_book(self):
        quests = read_quests(os.path.join(os.path.dirname(HERE), "config", "ftbquests"))
        book = questbook.read_book(quests)
        return book, {quest.where: quest for quest in book.values()}

    def test_the_first_sifting_quests_wait_for_the_flint_mesh(self):
        # E1
        book, by_name = self.real_book()
        flint = by_name["1. The Island / Flint Mesh"].id
        for title in ("Iron Pieces", "Copper Pieces", "Tin Pieces"):
            self.assertIn(flint, by_name[f"2. Sifting for Metal / {title}"].after, title)

    def test_the_steam_forge_hammer_waits_for_the_quest_that_asks_for_the_anvil(self):
        # E2
        book, by_name = self.real_book()
        self.assertIn("minecraft:anvil", by_name["Crafting in the World / Cracking Stones"].keys)
        self.assertIn(by_name["Crafting in the World / Cracking Stones"].id,
                      waits.waits_for(book)[by_name["3. Steam Age / Steam Forge Hammer"].id])

    def test_the_lv_hull_comes_after_the_cables_and_no_cable_quest_after_the_hull(self):
        # E3
        book, by_name = self.real_book()
        hull = by_name["4. Low Voltage / LV Machine Hull"]
        askers = [other for other in book.values() if "gtceu:tin_single_cable" in other.keys]
        self.assertTrue(required_askers(askers, waits.waits_for(book)[hull.id]))
        for other in askers:
            self.assertNotIn(hull.id, lines_behind(book, other.id), other.where)


class FactoryTest(unittest.TestCase):
    def test_factory_report_compares_logic_cores_before_and_after_buffer_recipe(self):
        output = io.StringIO()
        with mock.patch.object(
                factory, "factory_demand", return_value=(collections.Counter({"odd:logic_core": 20}), {})):
            with contextlib.redirect_stdout(output):
                factory.print_factory(None, None, None)
        self.assertIn("Logic cores: 32 before/20 after (12 fewer).", output.getvalue())

    def test_the_check_of_the_pack_reports_the_problems_of_its_forms(self):
        from form_fixtures import FakeReach

        gates = {"smoker": ["a:machine"]}
        with mock.patch.object(check_pack.prices, "cheapest", return_value=()), \
                mock.patch.object(check_pack, "factory_demand", return_value=(None, {"x": 1})), \
                mock.patch.object(check_pack, "station_gates", return_value=gates), \
                mock.patch.object(check_pack, "station_problems", return_value=["a station"]) as stations, \
                mock.patch.object(check_pack, "form_problems", return_value=iter(["a form"])) as problems, \
                mock.patch.object(check_pack, "machine_gate_problems",
                                  return_value=iter(["a machine gate"])) as machine, \
                mock.patch.object(check_pack, "casing_line_problems",
                                  return_value=iter(["a casing line"])) as casings:
            found = check_pack.station_findings(mock.Mock(), FakeReach(), {"k"})
        self.assertEqual(found, (gates, ["a station", "a form", "a machine gate", "a casing line"]))
        self.assertEqual(stations.call_args.args[2], {"x": 1})
        self.assertEqual(problems.call_args.args[1:], ({"x": 1}, {"k"}))
        self.assertEqual(machine.call_args.args[1:], ({"x": 1}, {"k"}))
        self.assertEqual(casings.call_args.args[1:], ({"x": 1}, {*check_pack.MACHINES, *check_pack.REST}))

    def test_counts_through_a_chain_and_stops_at_a_loop(self):
        priced = [("machine", 0, [Slot(["odd:part"], 4, True)], "a:machine", 1),
                  ("part", 0, [Slot(["a:block"], 1, True)], "odd:part", 2),
                  ("block", 0, [Slot(["a:ingot"], 9, True)], "a:block", 1),
                  ("ingot", 0, [Slot(["a:block"], 1, True)], "a:ingot", 9)]
        recipe = {key: name for name, _, _, key, _ in priced}
        items, crafts = factory.demand({"a:machine": 3}, dict.fromkeys(recipe, 1), recipe, priced)
        self.assertEqual((items["odd:part"], items["a:block"], crafts["part"]), (12, 12, 6))

    def flower_reach(self, stone):
        """A flower that turns stone into one of two kinds by chance, and a hull that takes stone in the slot."""
        rules = [Rule("flower/forest", [need("t:flower"), Slot(("t:stone",), 1, True)], [("t:forest", 1)]),
                 Rule("flower/plains", [need("t:flower"), Slot(("t:stone",), 1, True)], [("t:plains", 1)]),
                 Rule("hull", [stone, Slot(("t:plate",), 4, True)], [("t:hull", 1)])]
        kinds = {"flower/forest": "botania:marimorphosis", "flower/plains": "botania:marimorphosis",
                 "hull": "gtceu:assembler"}
        return types.SimpleNamespace(rules=rules, kinds=kinds)

    def test_a_recipe_type_that_only_gives_chances_counts_what_the_factory_uses_up_of_it(self):
        # The marimorphosis has no price, so demand() holds no craft of it. Each stone in a hull is one (#31).
        flower = {"botania:marimorphosis"}
        reach = self.flower_reach(Slot(("t:forest", "t:plains"), 1, True))
        self.assertEqual(factory.chance_crafts(reach, flower, {"hull": 66}), 66)
        self.assertEqual(factory.chance_crafts(reach, flower, {}), 0)
        # A type with a price counts its own crafts, so nothing is added for it.
        self.assertEqual(factory.chance_crafts(reach, {"gtceu:assembler"}, {"hull": 66}), 0)

    def test_a_slot_that_plain_stone_also_fits_or_that_keeps_the_block_needs_no_flower(self):
        flower = {"botania:marimorphosis"}
        for stone in (Slot(("t:forest", "t:stone"), 1, True), Slot(("t:forest",), 1, False)):
            self.assertEqual(factory.chance_crafts(self.flower_reach(stone), flower, {"hull": 66}), 0)


class FieldTest(unittest.TestCase):
    def test_the_generated_files_are_up_to_date(self):
        for path, text in gen_fields.files().items():
            with self.subTest(path), open(os.path.join(gen_fields.ROOT, path), newline="") as file:
                self.assertEqual(file.read(), text, "run scripts/gen_fields.py")

    def test_every_mark_has_a_block(self):
        for name, field in gen_fields.FIELDS.items():
            marks = set("".join(row for layer in field["layers"] for row in layer)) - {"-"}
            self.assertEqual(marks, set(field["blocks"]), name)

    def test_the_lv_and_mv_fields_make_what_they_made_before_the_field_core(self):
        made = {name: field["output"] for name, field in gen_fields.FIELDS.items()
                if name not in ("field_core", "ev_motor_core")}
        self.assertEqual(made, {
            "miniaturized_frame": ("odd:miniaturized_frame", 4),
            "cupronickel_coil": ("gtceu:cupronickel_coil_block", 6),
            "kanthal_coil": ("gtceu:kanthal_coil_block", 6), "forge_core": ("odd:forge_core", 4),
            "thermal_core": ("odd:thermal_core", 4), "reaction_core": ("odd:reaction_core", 4),
            "logic_core": ("odd:logic_core", 4), "machine_tiny": ("compactmachines:machine_tiny", 1),
            "machine_small": ("compactmachines:machine_small", 1),
            "machine_normal": ("compactmachines:machine_normal", 1),
            "machine_large": ("compactmachines:machine_large", 1),
            "machine_giant": ("compactmachines:machine_giant", 1),
            "machine_maximum": ("compactmachines:machine_maximum", 1)})
        self.assertEqual(gen_fields.FIELDS["forge_core"]["catalyst"], "gtceu:lv_electric_piston")

    def test_the_ev_motor_core_uses_all_five_layers_and_has_no_small_field_bypass(self):
        field = gen_fields.FIELDS["ev_motor_core"]
        self.assertEqual(field["output"], ("odd:ev_motor_core", 2))
        self.assertEqual(len(field["layers"]), 5)
        self.assertEqual(ev_field_shape(field), ((5, 5, 5, 5, 5),) * 5)
        self.assertEqual(
            sum(previous["output"][0] == "odd:ev_motor_core" for previous in gen_fields.FIELDS.values()),
            1,
        )
        recipe = json.loads(gen_fields.recipe(field))
        self.assertEqual(recipe["recipeSize"], 5)
        self.assertEqual(len(recipe["layers"]), 5)

    def test_compact_crafting_patterns_reverse_x_and_layers_for_compact_crafting(self):
        field = gen_fields.FIELDS["ev_motor_core"]
        recipe = json.loads(gen_fields.recipe(field))
        self.assertEqual(len(recipe["layers"]), 5)
        expected_patterns = [
            [[layer[z][4 - x] for z in range(5)] for x in range(5)]
            for layer in reversed(field["layers"])
        ]
        self.assertEqual([layer["pattern"] for layer in recipe["layers"]], expected_patterns)

        # The bottom authored row has a notch at x=3; reversed X puts it at pattern x=1.
        bottom_pattern = recipe["layers"][-1]["pattern"]
        self.assertEqual(bottom_pattern[1][0], "-")
        self.assertEqual(bottom_pattern[3][0], "T")
        self.assertEqual(bottom_pattern, [
            [field["layers"][0][z][4 - x] for z in range(5)]
            for x in range(5)
        ])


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
LATER_TIERS = {"shop_steam": {"lv", "mv", "hv", "ev"}, "shop_lv": {"mv", "hv", "ev"},
               "shop_mv": {"hv", "ev"}, "shop_hv": {"ev"}}


def needed(quests, where, found=None):
    """Returns (chapter, key) of every quest that the quest `where` needs, directly or not."""
    if found is None:
        found = {}
    if where in found:
        return found[where]
    direct = {layout.chapter_and_name(where[0], name) for name in quests[where]["after"]}
    result = set(direct)
    for before in direct:
        result.update(needed(quests, before, found))
    found[where] = result
    return result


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

    def test_ev_route_waits_for_hv_and_orders_the_void_miner_after_its_machines(self):
        modules, _, problems = self.real_shop()
        ev = {entry["key"]: entry for entry in modules["ev"].QUESTS}
        self.assertEqual(problems, [])
        self.assertEqual(modules["ev"].COIN, "odd:titanium_coin")
        self.assertEqual(ev["ev_hull"]["after"], [
            "hv/ore_factory", "hv/hv_field_generator", "hv/hv_emitter", "hv/stainless_coin", "ev_casing"])
        self.assertEqual(ev["ev_motor"]["after"], ["ev_hull", "ev_motor_core"])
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
        self.assertEqual(len(lines), 28)
        self.assertEqual(sum(shown for _, _, shown in lines), 23)
        self.assertEqual({entry["key"] for entry in chapter.QUESTS if entry["hide_lines"]},
                         {"terrasteel", "emitters_and_sensors"})
        x = [entry["x"] for entry in chapter.QUESTS]
        self.assertLessEqual(max(x) - min(x), 16)

    def test_ev_visible_prerequisite_graph_is_connected(self):
        chapter = importlib.import_module("chapters.ev")
        neighbors = collections.defaultdict(set)
        for start, end, shown in layout.same_chapter_lines("ev", chapter):
            if shown:
                neighbors[start["key"]].add(end["key"])
                neighbors[end["key"]].add(start["key"])
        visited = {chapter.QUESTS[0]["key"]}
        pending = list(visited)
        while pending:
            more = neighbors[pending.pop()] - visited
            visited.update(more)
            pending.extend(more)
        self.assertEqual(visited, {entry["key"] for entry in chapter.QUESTS})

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

    def chapters_needed(self, quests, page, buy):
        """Returns the chapter of the first quest that a buy quest opens after, and of every quest before it."""
        first = layout.chapter_and_name(page, buy["after"][0])
        return {chapter for chapter, _ in needed(quests, first) | {first}}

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


if __name__ == "__main__":
    unittest.main()

"""Tests for the five forms of crafting that gate MV: Blood Magic's alchemy table, alchemy array and
Alchemical Reaction Chamber, and Botania's brewery and marimorphosis.

GateFormsTest runs the check of scripts/checks/forms.py on small rule sets. StationRecipesTest reads
the KubeJS scripts and the MV quests. test_checks.py imports both, so `python scripts/test_checks.py`
runs these too. Against the real recipes, `python scripts/check_pack.py` runs the same check.
"""
import os
import re
import sys
import types
import unittest
from collections import Counter
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

from chapters import mv  # noqa: E402
from checks import forms  # noqa: E402
from checks.adapter import Context  # noqa: E402
from checks.recipes import ADAPTERS  # noqa: E402
from checks.rules import Reader, Rule, Slot  # noqa: E402

SCRIPTS = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts")
TABLE = "bloodmagic:alchemytable"


def read_script(name):
    with open(os.path.join(SCRIPTS, name), encoding="utf-8") as handle:
        return handle.read()


def found_in(pattern, text):
    """The match of a pattern, which a test cannot go on without."""
    found = re.search(pattern, text, re.DOTALL)
    if found is None:
        raise AssertionError(f"no match for {pattern}")
    return found


def step(name, wants, makes, amount=1):
    return Rule(name, [Slot((wants,), 1, True)], [(makes, amount)])


class GateFormsTest(unittest.TestCase):
    """E1 and E2: without every recipe of a form, a player loses a quest item."""

    def setUp(self):
        start = mock.patch.object(forms.world, "START", {"steel": 1000})
        start.start()
        self.addCleanup(start.stop)
        self.kinds = {"odd:bearing": TABLE, "odd:motor": "gtceu:assembler", "odd:by_hand": "minecraft:crafting_shaped"}
        self.rules = [step("odd:bearing", "steel", "bearing", 4), step("odd:motor", "bearing", "motor")]

    def test_a_form_gates_what_only_it_makes_a_way_to(self):
        self.assertEqual(forms.lost_without(self.rules, self.kinds, TABLE, ["motor", "steel"]), ["motor"])

    def test_a_second_route_to_the_same_item_means_no_gate(self):
        rules = self.rules + [step("odd:by_hand", "steel", "motor")]
        self.assertEqual(forms.lost_without(rules, self.kinds, TABLE, ["motor"]), [])

    def test_an_item_that_a_player_never_reaches_is_not_counted_as_lost(self):
        self.assertEqual(forms.lost_without(self.rules, self.kinds, TABLE, ["nowhere"]), [])

    def test_a_form_that_takes_nothing_away_is_reported(self):
        gate = forms.Gate("the test table", TABLE, "motor", ("bearing",))
        lines = list(forms.gate_problems(gate, [], 50))
        self.assertEqual(len(lines), 1)
        self.assertIn("gates nothing", lines[0])

    def test_a_form_that_a_factory_barely_uses_is_a_toll(self):
        gate = forms.Gate("the test table", TABLE, "motor", ("bearing",))
        lines = list(forms.gate_problems(gate, ["motor"], forms.MIN_CRAFTS - 1))
        self.assertEqual(len(lines), 1)
        self.assertIn("toll", lines[0])
        self.assertEqual(list(forms.gate_problems(gate, ["motor"], forms.MIN_CRAFTS)), [])

    def test_a_recipe_of_the_form_counts_its_crafts_and_a_flower_counts_the_parts(self):
        demanded = (Counter({"bearing": 186, "stone": 66}), Counter({"odd:bearing": 46}))
        table = forms.Gate("t", TABLE, "motor", ("bearing",))
        flower = forms.Gate("f", "botania:marimorphosis", "hull", ("stone", "other_stone"))
        recipe = {"bearing": "odd:bearing"}
        self.assertEqual(forms.crafts_of(table, self.kinds, demanded, recipe), 46)
        self.assertEqual(forms.crafts_of(flower, self.kinds, demanded, recipe), 66)

    def test_a_craft_of_the_same_item_by_another_form_is_not_counted(self):
        demanded = (Counter({"bearing": 186}), Counter({"odd:by_hand": 99}))
        gate = forms.Gate("t", TABLE, "motor", ("bearing",))
        self.assertEqual(forms.crafts_of(gate, self.kinds, demanded, {"bearing": "odd:by_hand"}), 186)

    def test_a_form_that_gated_before_must_still_gate(self):
        with mock.patch.object(forms, "KEPT", (TABLE,)):
            self.assertEqual(list(forms.kept_problems(self.rules, self.kinds, ["motor"])), [])
            rules = self.rules + [step("odd:by_hand", "steel", "motor")]
            lines = list(forms.kept_problems(rules, self.kinds, ["motor"]))
        self.assertEqual(len(lines), 1)
        self.assertIn(TABLE, lines[0])

    def test_the_five_forms_are_named_by_their_recipe_types(self):
        self.assertEqual([gate.kind for gate in forms.GATES], [
            "bloodmagic:alchemytable", "bloodmagic:array", "bloodmagic:arc", "botania:brew", "botania:marimorphosis"])
        self.assertEqual(len(forms.STONES), 8)

    def test_every_form_that_gated_before_is_still_listed(self):
        for kind in ("bloodmagic:altar", "botania:mana_infusion", "botania:runic_altar", "create:sequenced_assembly"):
            self.assertIn(kind, forms.KEPT)


class BrewReadingTest(unittest.TestCase):
    """The pack check tells two brews apart, which the item ID of a vial alone cannot."""

    def setUp(self):
        exports = types.SimpleNamespace(items={"botania:vial", "botania:flask"}, fluids=set(), block_items={},
                                        item_tags={}, fluid_tags={}, block_tags={})
        self.read = Reader(exports)
        self.context = Context(self.read, {}, ADAPTERS)

    def test_an_ingredient_that_asks_for_one_brew_reads_as_that_brew(self):
        wanted = {"type": "forge:partial_nbt", "item": "botania:brew_vial", "nbt": '{brewKey:"botania:speed"}'}
        self.assertEqual(self.read.slot(wanted).options, ("botania:brew_vial[botania:speed]",))
        self.assertEqual(self.read.slot({"item": "botania:brew_vial"}).options, ("botania:brew_vial",))

    def test_the_brewery_fills_a_vial_or_a_flask_with_the_brew(self):
        recipe = {"type": "botania:brew", "brew": "botania:speed",
                  "ingredients": [{"item": "minecraft:nether_wart"}, {"item": "minecraft:sugar"}]}
        found = list(ADAPTERS["botania:brew"](recipe, self.context))
        self.assertEqual([made for _, made in found], [
            [("botania:brew_vial[botania:speed]", 1)], [("botania:brew_flask[botania:speed]", 1)]])
        slots = found[0][0]
        self.assertEqual({slot.options[0] for slot in slots if not slot.consumed}, {"botania:brewery", "@mana"})
        self.assertEqual({slot.options[0] for slot in slots if slot.consumed},
                         {"botania:vial", "minecraft:nether_wart", "minecraft:sugar"})


class StationRecipesTest(unittest.TestCase):
    """The recipes in KubeJS and the quests of the MV chapter that carry the five gates."""

    @property
    def quests(self):
        return {entry["key"]: entry for entry in mv.QUESTS}

    def text(self, key):
        return " ".join(self.quests[key]["text"])

    def test_each_station_makes_its_part_in_a_recipe_of_its_own_type(self):
        script = read_script("alchemy.js")
        for kind, part in ((TABLE, "odd:oiled_bearing"), ("bloodmagic:array", "odd:etched_rod"),
                           ("bloodmagic:arc", "odd:cut_gasket")):
            found_in(rf"type: '{kind}'.*?output: \{{ item: '{part}'", script)

    def test_the_motor_and_the_piston_lose_their_grid_recipes_and_take_the_parts_in_an_assembler(self):
        script = read_script("alchemy.js")
        for machine in ("motor", "piston"):
            self.assertIn(f"event.remove({{ id: 'gtceu:shaped/electric_{machine}_mv' }})", script)
            self.assertIn(f"event.remove({{ id: 'gtceu:assembler/electric_{machine}_mv' }})", script)
        self.assertRegex(script, r"assembler\('odd:mv_electric_motor'\)[^;]*?'odd:oiled_bearing'")
        self.assertRegex(script, r"assembler\('odd:mv_electric_piston'\)[^;]*?'odd:etched_rod'")

    def test_the_pump_takes_a_gasket_and_only_an_assembler_makes_it(self):
        script = read_script("blood_magic.js")
        self.assertIn("'odd:cut_gasket'", found_in(r"assembler\('odd:mv_electric_pump'\)(.*?)\.duration", script).group(1))
        self.assertNotIn("event.shaped('gtceu:mv_electric_pump'", script)

    def test_the_conveyor_module_takes_the_speed_brew_and_has_no_grid_recipe(self):
        script = read_script("create.js")
        self.assertIn("Item.of('botania:brew_vial', '{brewKey:\"botania:speed\"}').weakNBT()", script)
        self.assertRegex(script, r"if \(!brew\) \{\s+event\.shaped\(conveyor")
        self.assertIn("brew ? [part, `2x ${motor}`, brew]", script)

    def test_the_hull_takes_metamorphic_stone_by_hand_and_in_an_assembler(self):
        script = read_script("compact_crafting.js")
        grid = found_in(r"event\.shaped\('gtceu:mv_machine_hull', \[([^\]]*)\], \{(.*?)\}\)", script)
        self.assertIn("M: '#odd:metamorphic_stones'", grid.group(2))
        self.assertEqual(grid.group(1).count("M"), 1)
        self.assertRegex(script, r"assembler\(`odd:mv_machine_hull_\$\{metal\}`\)[^;]*?'#odd:metamorphic_stones'")

    def test_the_tag_holds_the_eight_kinds_that_a_marimorphosis_makes(self):
        script = read_script("botania.js")
        self.assertIn("event.add('odd:metamorphic_stones'", script)
        biomes = found_in(r"const biomes = \[([^\]]*)\]", script).group(1)
        self.assertEqual(len(re.findall(r"'(\w+)'", biomes)), 8)

    def test_the_new_parts_are_registered_and_drawn(self):
        with open(os.path.join(HERE, "..", "kubejs", "startup_scripts", "parts.js"), encoding="utf-8") as handle:
            startup = handle.read()
        for part in ("oiled_bearing", "etched_rod", "cut_gasket"):
            self.assertIn(f"part('{part}'", startup)
            texture = os.path.join(HERE, "..", "kubejs", "assets", "odd", "textures", "item", part + ".png")
            self.assertTrue(os.path.exists(texture), f"{part} has no texture")

    def test_each_gate_has_a_gate_quest_that_says_how_to_do_it_by_hand_and_how_to_automate_it(self):
        for key, station in (("bearing", "bloodmagic:alchemytable"), ("etched_rod", "bloodmagic:arcaneashes"),
                             ("gasket", "bloodmagic:alchemicalreactionchamber"), ("brewed_vial", "botania:brewery"),
                             ("metamorphic", "botania:marimorphosis")):
            quest = self.quests[key]
            self.assertEqual(quest["shape"], "gear", key)
            self.assertIn(station, [task["item"] for task in quest["tasks"] if task["type"] == "item"], key)
            self.assertGreaterEqual(len(quest["text"]), 2, key)
            self.assertRegex(quest["text"][1], r"(?i)hopper|pipe|turtle", key)

    def test_the_automation_is_a_setup_in_the_world_and_not_only_a_pattern(self):
        for key in ("bearing", "etched_rod", "gasket", "brewed_vial", "metamorphic"):
            self.assertNotIn("pattern", " ".join(self.quests[key]["text"][1:]), key)

    def test_the_machine_part_quests_wait_for_the_gate_quest_of_the_part_they_need(self):
        waits = {"mv_motor": "bearing", "mv_pump": "gasket", "mv_hull": "metamorphic", "gasket": "bearing"}
        for later, earlier in waits.items():
            self.assertIn(earlier, self.quests[later]["after"], later)
        for earlier in ("etched_rod", "brewed_vial"):
            self.assertIn(earlier, self.quests["mv_assembler"]["after"])

    def test_the_quests_that_describe_a_part_name_the_new_input(self):
        self.assertIn("oiled bearing", self.text("mv_motor"))
        self.assertIn("gasket", self.text("mv_pump"))
        self.assertIn("metamorphic", self.text("mv_hull"))
        self.assertIn("etched rod", self.text("mv_assembler"))

"""Tests for the six forms of crafting that Ex Nihilo's tools and the falling anvil make a gate.

test_checks.py imports FormsTest, so `python scripts/test_checks.py` runs these too. The tests that
read the recipes of the last server boot run only when that boot left its export behind.
"""
import importlib
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]

from checks import exports, forms, world  # noqa: E402
from checks.factory import factory_demand  # noqa: E402
from checks.reach import Reach  # noqa: E402
from checks.references import quest_tasks, read_quests  # noqa: E402
from checks.rules import Rule, need  # noqa: E402
from checks.solver import Solver  # noqa: E402

# The form, the part that only it makes, the quest key, the chapter that holds it, the script that
# needs the part, and a thing that a player loses without it.
GATES = [
    ("hammer", "odd:glass_wool", "glass_wool", "mv", "blood_magic.js", "gtceu:phenolic_printed_circuit_board"),
    ("crook", "odd:plant_fibre", "plant_fibre", "mv", "blood_magic.js", "gtceu:mv_electric_pump"),
    ("crucible", "fluid:odd:molten_resin", "resin", "mv", "blood_magic.js", "gtceu:phenolic_circuit_board"),
    ("barrel solidifying", "odd:salt_crust", "salt", "ae2", "ae2.js", "ae2:logic_processor"),
    ("composting", "allthecompressed:dirt_2x", "soil", "electronics", "lychee.js", "odd:crystal_bed"),
    ("falling anvil", "odd:carbon_sheet", "carbon_sheet", "mv", "create.js", "gtceu:mv_machine_casing"),
]


def script(name):
    with open(os.path.join(ROOT, "kubejs", "server_scripts", name), encoding="utf-8", newline="") as file:
        return file.read()


def solver_for(rules):
    return Solver(rules, world.START, unlikely=world.NEVER_FOUND.fullmatch)


class FakeReach:
    """Three recipes: a hammer makes wool from glass, an anvil makes a sheet, and a pump needs both."""

    def __init__(self):
        self.rules = [
            Rule("t:hammer/wool", [need("t:hammer"), need("t:glass")], [("t:wool", 4)]),
            Rule("t:anvil/sheet", [need("t:anvil"), need("t:coal_block")], [("t:sheet", 8)]),
            Rule("t:pump", [need("t:wool"), need("t:sheet")], [("t:pump", 1)]),
            Rule("t:plain", [need("t:glass")], [("t:window", 1)]),
        ]
        self.kind_of = {"t:hammer/wool": "exnihilosequentia:crushing", "t:anvil/sheet": "lychee:block_crushing",
                        "t:pump": "minecraft:crafting_shaped", "t:plain": "minecraft:crafting_shaped"}
        self.start = {key: float("inf") for key in ("t:hammer", "t:glass", "t:anvil", "t:coal_block")}


class FormMechanismTest(unittest.TestCase):
    def solve(self, rules):
        return Solver(rules, FakeReach().start)

    def test_taking_out_a_form_removes_exactly_its_recipes(self):
        reach = FakeReach()
        left = forms.rules_without(reach, "hammer")
        self.assertEqual([rule.name for rule in left], ["t:anvil/sheet", "t:pump", "t:plain"])
        self.assertEqual(len(forms.rules_without(reach, "falling anvil")), 3)

    def test_a_player_without_the_form_loses_what_only_it_makes(self):
        reach = FakeReach()
        lost = forms.lost_quest_items(reach, "hammer", self.solve, ["t:wool", "t:pump", "t:window", "t:sheet"])
        self.assertEqual(lost, ["t:wool", "t:pump"])

    def test_a_form_that_gates_nothing_loses_nothing(self):
        reach = FakeReach()
        reach.rules.append(Rule("t:bypass", [need("t:glass")], [("t:wool", 1)]))
        reach.kind_of["t:bypass"] = "minecraft:crafting_shaped"
        self.assertEqual(forms.lost_quest_items(reach, "hammer", self.solve, ["t:wool", "t:pump"]), [])

    def test_the_crafts_of_a_form_add_up_over_its_recipes_only(self):
        crafts = {"t:hammer/wool": 12.5, "t:pump": 30, "t:anvil/sheet": 11}
        self.assertEqual(forms.crafts_of(FakeReach(), "hammer", crafts), 12.5)
        self.assertEqual(forms.crafts_of(FakeReach(), "falling anvil", crafts), 11)

    def test_every_form_has_recipe_types_and_none_repeats_another(self):
        seen = set()
        for kinds in {**forms.FORMS, **forms.GATES_TODAY}.values():
            self.assertTrue(kinds)
            self.assertFalse(seen & kinds)
            seen |= kinds
        self.assertEqual(set(forms.FORMS), {gate[0] for gate in GATES})


class FormScriptsTest(unittest.TestCase):
    def test_the_six_recipes_each_make_their_part_in_their_own_form(self):
        # E1: one recipe of each form makes the part, and the type is the form's own.
        text = script("nihilo.js")
        makers = {"hammer": ("exnihilosequentia:crushing", "odd:glass_wool"),
                  "crook": ("exnihilosequentia:harvest", "odd:plant_fibre"),
                  "crucible": ("exnihilosequentia:melting", "odd:molten_resin"),
                  "barrel solidifying": ("exnihilosequentia:solidifying", "odd:salt_crust")}
        for form, (kind, part) in makers.items():
            self.assertIn(kind, forms.FORMS[form])
            block = re.search(r"event\.custom\(\{\s*type: '" + re.escape(kind) + r"'(.*?)\}\)\.id\('odd:nihilo/",
                              text, re.S)
            self.assertIsNotNone(block, form)
            self.assertIn(part, block.group(1), form)
        anvil = script("lychee.js")
        self.assertIn("landing_block: 'minecraft:coal_block'", anvil)
        self.assertIn("lycheeDrop('odd:carbon_sheet', 8)", anvil)

    def test_no_other_script_makes_a_part_of_a_form(self):
        # E1: a second maker would be a way around the form.
        made = {"glass_wool": "nihilo.js", "plant_fibre": "nihilo.js", "molten_resin": "nihilo.js",
                "salt_crust": "nihilo.js", "carbon_sheet": "lychee.js"}
        outputs = ("itemOutputs", "outputFluids", "result", "output:", "lycheeDrop", "fluidResult")
        folder = os.path.join(ROOT, "kubejs", "server_scripts")
        for part, maker in made.items():
            for name in sorted(os.listdir(folder)):
                if name == maker:
                    continue
                for line in script(name).splitlines():
                    if f"odd:{part}" in line:
                        self.assertFalse(any(word in line for word in outputs), f"{name} makes odd:{part}: {line}")

    def test_each_part_goes_into_a_recipe_that_a_machine_or_a_circuit_needs(self):
        consumers = {"odd:glass_wool": ("blood_magic.js", 1), "odd:plant_fibre": ("blood_magic.js", 2),
                     "odd:molten_resin": ("blood_magic.js", 1), "odd:salt_crust": ("ae2.js", 1),
                     "odd:carbon_sheet": ("create.js", 1), "allthecompressed:dirt_2x": ("lychee.js", 1)}
        for part, (name, least) in consumers.items():
            self.assertGreaterEqual(script(name).count(part) + script(name).count(part.split(":")[1]), least, part)
        self.assertIn("S: 'odd:plant_fibre'", script("blood_magic.js"))
        self.assertIn("'2x odd:plant_fibre'", script("blood_magic.js"))
        self.assertIn("F: { item: 'odd:carbon_sheet' }", script("create.js"))
        self.assertIn("'allthecompressed:dirt_2x'", script("lychee.js"))

    def test_dirt_comes_from_a_barrel_and_nothing_else(self):
        # E1: composting is a gate only when the ways around the barrel are gone.
        text = script("nihilo.js")
        self.assertIn("event.remove({ id: 'exnihilosequentia:sifting/ens_dirt' })", text)
        self.assertIn("event.remove({ id: 'gtceu:macerator/dirt_from_bio_chaff' })", text)
        self.assertEqual(world.START["minecraft:dirt"], 55)
        self.assertNotIn("minecraft:dirt", [key for key, amount in world.START.items() if amount == world.ENDLESS])

    def test_the_hand_recipes_the_script_replaces_stay_gone(self):
        # Keeps: the crystal bed has no shaped recipe, so the dirt block cannot be skipped.
        self.assertNotIn("event.shaped('odd:crystal_bed'", script("lychee.js"))
        self.assertIn("event.recipes.gtceu.assembler('odd:crystal_bed')", script("lychee.js"))


class FormQuestTest(unittest.TestCase):
    def quest_of(self, chapter, key):
        module = importlib.import_module(f"chapters.{chapter}")
        return {entry["key"]: entry for entry in module.QUESTS}[key]

    def test_every_form_has_a_gear_quest_for_its_part(self):
        # E1: the quest book has a gate quest, the gear shaped kind, for each of the six.
        for form, part, key, chapter, _, _ in GATES:
            entry = self.quest_of(chapter, key)
            self.assertEqual(entry["shape"], "gear", form)
            asked = entry["tasks"][0]
            self.assertEqual(asked.get("item") or "fluid:" + asked["fluid"], part, form)

    def test_every_gate_quest_says_how_to_do_it_by_hand_and_how_to_automate_it(self):
        for form, _, key, chapter, _, _ in GATES:
            text = self.quest_of(chapter, key)["text"]
            self.assertEqual(len(text), 2, form)
            self.assertTrue(text[1].startswith("To automate it,"), form)
            self.assertNotIn("To automate it", text[0], form)

    def test_the_quest_that_needs_a_part_comes_after_the_gate_quest(self):
        needing = {("mv", "good_circuit"): ["glass_wool", "resin"], ("mv", "mv_pump"): ["plant_fibre"],
                   ("mv", "mv_casing"): ["carbon_sheet"], ("ae2", "processors"): ["salt"],
                   ("electronics", "crystal_bed"): ["soil"]}
        for (chapter, key), gates in needing.items():
            after = self.quest_of(chapter, key)["after"]
            for gate in gates:
                self.assertIn(gate, after, f"{chapter}/{key}")

    def test_a_hidden_line_is_only_used_where_a_crossing_cannot_be_avoided(self):
        hidden = [key for key in ("good_circuit", "mv_casing", "mv_pump", "mv_sensor")
                  if self.quest_of("mv", key)["hide_lines"]]
        self.assertEqual(hidden, ["good_circuit", "mv_casing", "mv_sensor"])


@unittest.skipUnless(os.path.exists(os.path.join(ROOT, exports.EXPORT_DIR, "recipes.json")),
                     "needs the export of a test server boot")
class FormExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exports = exports.load_exports(ROOT)
        cls.exports.load_recipes()
        cls.reach = Reach(cls.exports)
        cls.quests = list(quest_tasks(read_quests(os.path.join(ROOT, "config", "ftbquests"))))
        cls.keys = [key for _, _, key in cls.quests]

    def lost(self, form):
        return forms.lost_quest_items(self.reach, form, solver_for, self.keys)

    def test_without_each_form_a_player_cannot_reach_its_part_or_what_the_part_makes(self):
        # E1: removing every recipe of the form leaves a quest item out of reach.
        for form, part, _, _, _, thing in GATES:
            self.assertIn(part, self.lost(form), form)
            self.assertFalse(solver_for(forms.rules_without(self.reach, form)).reaches(thing), form)

    def test_each_form_takes_at_least_ten_crafts_in_the_mv_factory(self):
        # E1: the factory of the tier that the form gates takes at least 10 crafts of it.
        from prices import cheapest
        _, crafts = factory_demand(*cheapest(self.exports, self.reach))
        for form in forms.FORMS:
            self.assertGreaterEqual(forms.crafts_of(self.reach, form, crafts), forms.MIN_CRAFTS, form)

    def test_every_form_that_gated_the_mv_factory_before_still_gates_it(self):
        # Keeps: every form of crafting that a player needs for the MV factory today.
        for form in forms.GATES_TODAY:
            self.assertTrue(self.lost(form), form)

import unittest
from types import SimpleNamespace

from checks.blood_magic import ACTIONS
from checks.iv import BARE, BARE_ROUTES, PRINTED, PRINTED_ROUTES, SLATE, fiber_board_problems
from checks.pack import recipe_problems
from checks.rules import Reader
from checks.solver import Solver
from checks.world import ENDLESS
from test_checks_gate_fixtures import gate_test_pack


def slot(item, count=1):
    return {"content": {"type": "gtceu:sized", "count": count, "ingredient": {"item": item}}}


def recipe(name, target, required):
    return {"id": name, "json": {"inputs": {"item": [slot(required)]}, "outputs": {"item": [slot(target)]}}}


def stock():
    return ([recipe(name, BARE, SLATE) for name in sorted(BARE_ROUTES)]
            + [recipe(name, PRINTED, BARE) for name in sorted(PRINTED_ROUTES)])


def problems(recipes, tags=None):
    return fiber_board_problems(SimpleNamespace(recipes=recipes, item_tags=tags or {}))


class IVBoardTest(unittest.TestCase):
    def test_exact_native_routes(self):
        self.assertEqual(problems(stock()), [])

    def test_pack_recipe_check_rejects_a_missing_native_iv_route(self):
        exports = gate_test_pack()
        self.assertEqual(recipe_problems(exports), [])
        missing = "gtceu:large_chemical_reactor/fiber_board"
        exports.recipes = [recipe for recipe in exports.recipes if recipe["id"] != missing]
        self.assertEqual(recipe_problems(exports), [(f"missing IV board recipe {missing}", None)])

    def test_every_bare_route_consumes_one_slate(self):
        for required in ([], [slot(SLATE, 2)], [{**slot(SLATE), "chance": 0}],
                         [{"content": {"type": "gtceu:sized", "count": 1,
                                       "ingredient": [{"item": SLATE}, {"item": "minecraft:stone"}]}}]):
            for index in range(2):
                recipes = stock()
                recipes[index]["json"]["inputs"]["item"] = required
                self.assertEqual(len(problems(recipes)), 1)

    def test_etching_requires_bare_and_no_extra_slate(self):
        for index in range(2, 6):
            recipes = stock()
            recipes[index]["json"]["inputs"]["item"] += [slot(SLATE)]
            self.assertEqual(len(problems(recipes)), 1)
            recipes[index]["json"]["inputs"]["item"] = [slot("minecraft:stone")]
            self.assertEqual(len(problems(recipes)), 1)

    def test_rejects_alternate_recipe_formats(self):
        for target in (BARE, PRINTED):
            for field in ("result", "results", "output", "outputs"):
                recipes = stock() + [{"id": "odd:bypass", "json": {field: target}}]
                self.assertEqual(problems(recipes), ["unexpected IV board producer odd:bypass"])

    def test_tagged_slate_is_not_allowed_in_etching(self):
        recipes = stock()
        recipes[2]["json"]["inputs"]["item"] += [{"content": {"ingredient": {"tag": "odd:slates"}}}]
        self.assertEqual(len(problems(recipes, {"odd:slates": [SLATE]})), 1)

    def test_required_routes_cannot_disappear(self):
        for index in range(6):
            recipes = stock()
            recipes.pop(index)
            self.assertEqual(len(problems(recipes)), 1)

    def test_dungeon_requires_full_native_prerequisites(self):
        rule = dungeon_rule()
        starts = {slot.options[0]: ENDLESS for slot in rule.slots}
        self.assertTrue(Solver([rule], starts).reaches("bloodmagic:strong_tau"))
        for key in starts:
            without = {item: value for item, value in starts.items() if item != key}
            self.assertFalse(Solver([rule], without).reaches("bloodmagic:strong_tau"), key)

    def test_dungeon_requires_all_36_ritual_stones(self):
        rule = dungeon_rule()
        self.assertEqual(next(slot.amount for slot in rule.slots if "bloodmagic:ritualstone" in slot.options), 36)


def dungeon_rule():
    action = next(action for action in ACTIONS if action[0] == "exploring the Blood Magic simple dungeon")
    return Reader(SimpleNamespace()).world_rule(*action)

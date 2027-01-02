"""IV storage must use the timed native Ender Crafter after the IV assembler."""
from .recipe_data import recipe_children, recipe_data

SUBSTRATE = "odd:iv_storage_substrate"
LOWER = "ae2:cell_component_64k"
FINAL = "ae2:cell_component_256k"
LARGER = "megacells:cell_component_1m"
ASSEMBLER_ID = "odd:assembler/iv_storage_substrate"
ENDER_ID = "odd:ender_crafter/cell_component_256k"
LARGER_ID = "odd:assembler/cell_component_1m"


def contains_item(value, item):
    if isinstance(value, str):
        return value == item
    return any(contains_item(child, item) for child in recipe_children(value))


def producers(recipes, item):
    return [recipe for recipe in recipes if any(contains_item(recipe_data(recipe).get(field), item)
                                                for field in ("outputs", "results", "result", "output"))]


def sole_recipe(recipes, item, expected_id):
    makers = producers(recipes, item)
    if [recipe["id"] for recipe in makers] != [expected_id]:
        return None
    return recipe_data(makers[0])


def sized(kind, name, count=1):
    return {"content": {"type": "gtceu:sized", "count": count, "ingredient": {kind: name}}}


def substrate_recipe_problems(data):
    inputs = {"item": [sized("item", "ae2:calculation_processor"), sized("tag", "gtceu:circuits/iv")],
              "fluid": [{"content": {"amount": 144, "value": [{"fluid": "gtceu:soldering_alloy"}]}}]}
    checks = ((data.get("type") == "gtceu:assembler", "must use an assembler"),
              (data.get("duration") == 400, "must take 400 ticks"),
              (data.get("tickInputs") == {"eu": [{"content": 7680}]}, "must use 7680 EU/t"),
              (data.get("inputs") == inputs, "must take calculation processor, IV circuit and 144mB solder"),
              (data.get("outputs") == {"item": [sized("item", SUBSTRATE)]}, "must make one substrate"))
    return [f"IV storage substrate {message}" for valid, message in checks if not valid]


def ender_recipe_problems(data):
    result = data.get("result", {})
    checks = ((data.get("type") == "extendedcrafting:shaped_ender_crafter", "must use native shaped Ender crafting"),
              (data.get("craftingTime") == 60, "must take 60 seconds before alternator acceleration"),
              (data.get("pattern") == [" C ", "CSC"], "must use three 64k components around one substrate"),
              (data.get("key") == {"C": {"item": LOWER}, "S": {"item": SUBSTRATE}}, "has wrong ingredients"),
              (result.get("item") == FINAL and result.get("count", 1) == 1, "must make one 256k component"))
    return [f"IV Ender storage recipe {message}" for valid, message in checks if not valid]


def larger_recipe_problems(data):
    if sized("item", FINAL, 3) not in data.get("inputs", {}).get("item", []):
        return ["the 1m storage component must still take three IV 256k components"]
    return []


def iv_storage_problems(exports):
    problems = []
    for item, name, check in ((SUBSTRATE, ASSEMBLER_ID, substrate_recipe_problems),
                              (FINAL, ENDER_ID, ender_recipe_problems), (LARGER, LARGER_ID, larger_recipe_problems)):
        data = sole_recipe(exports.recipes, item, name)
        if data is None:
            problems.append(f"{item} must have exactly one producer, {name}")
            continue
        problems += check(data)
    return problems

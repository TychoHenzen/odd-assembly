"""Reads item and tag names from exported recipe data."""


def recipes_with_output(recipes, output_item):
    return [
        recipe for recipe in recipes
        if output_item in recipe_item_names(recipe_data(recipe).get("outputs", {}))
    ]


def recipe_data(recipe):
    return recipe.get("json", recipe)


def recipe_item_names(value):
    names = set()
    pending = [value]
    while pending:
        current = pending.pop()
        names.update(recipe_value_names(current))
        pending.extend(recipe_children(current))
    return names


def recipe_value_names(value):
    if not isinstance(value, dict):
        return set()
    return {value[key] for key in ("item", "tag") if isinstance(value.get(key), str)}


def recipe_children(value):
    if isinstance(value, dict):
        return value.values()
    if isinstance(value, list):
        return value
    return ()

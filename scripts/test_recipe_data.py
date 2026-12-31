"""Small recipe fixtures shared by recipe tests."""


def item_recipe(recipe_id, output, items):
    return {
        "id": recipe_id,
        "json": {
            "inputs": {"item": [
                {"content": {"type": "gtceu:sized", "count": 1, "ingredient": {"item": item}}}
                for item in items]},
            "outputs": {"item": [
                {"content": {"type": "gtceu:sized", "count": 1, "ingredient": {"item": output}}}]}
        }
    }

"""Works out what everything costs in raw materials, from the pack's own recipes.

The caller sets the value of the raw materials. Every other item costs what its cheapest
recipe takes, plus its power, mana or blood and a little for the work. A value that is set by hand always wins, so a
cheap side road can never lower it.
"""
from collections import defaultdict, deque

from . import lychee

# What one craft adds. It keeps things that take only free materials from costing nothing.
WORK = 0.02
# What a recipe uses besides items, for each EU, mana and life point. A piece of coal gives
# roughly 30000 EU or 2400 mana.
EU, MANA, BLOOD = 0.00002, 0.00025, 0.0005
FULL_CHANCE = 10000
OUTPUT_FIELDS = ("outputs", "results", "result", "output")
# These recipes only give chances, although their data does not say so for the orechid. A
# drop that comes from nowhere else needs a value set by hand.
ONLY_CHANCES = {"exnihilosequentia:sifting", "botania:orechid", "botania:orechid_ignem", "botania:marimorphosis"}
# Costs settle after a few passes. A recipe loop that gains something never settles.
MAX_CHANGES = 200


def missed(recipe, read):
    """How much of each output a recipe fails to give on average, because of its chances. A
    byproduct at ten percent counts as a tenth of an item, so it costs ten crafts."""
    if recipe["type"].startswith("lychee:") and recipe["type"] != "lychee:crafting":
        return lychee.missed(recipe, read)
    found = defaultdict(float)

    def search(data):
        if isinstance(data, list):
            for entry in data:
                search(entry)
        elif isinstance(data, dict):
            full = data.get("maxChance", FULL_CHANCE if "content" in data else 1)
            if data.get("chance", full) < full:
                key, amount = read.output(data.get("content", data))
                found[key] += amount * (1 - data["chance"] / full)
            else:
                for entry in data.values():
                    search(entry)

    for field in OUTPUT_FIELDS:
        search(recipe.get(field))
    return found


def effort(recipe):
    ticks = recipe.get("duration", 0)
    eu = sum(entry["content"] for entry in recipe.get("tickInputs", {}).get("eu", ()))
    return WORK + ticks * eu * EU + recipe.get("mana", 0) * MANA + (recipe.get("altarSyphon", 0) + recipe.get("syphon", 0)) * BLOOD


def priced_rules(rules, recipes, read, reaches):
    """Yields (name, effort, inputs, output, average amount) for the rules a player can use."""
    by_name = {recipe["id"]: recipe["json"] for recipe in recipes}
    for rule in rules:
        inputs = [slot for slot in rule.slots if slot.consumed]
        recipe = by_name.get(rule.name)
        # Actions without an input, such as a mob farm, say nothing about the effort.
        if not inputs or (recipe and recipe["type"] in ONLY_CHANCES):
            continue
        # GregTech sometimes counts a part twice when it recycles, so a recycled item never sets
        # a price. Melting is filed under recycling too, and it is the way to molten metal.
        if rule.recycling and not all(key.startswith("fluid:") for key, _ in rule.outputs):
            continue
        if not all(any(map(reaches, slot.options)) for slot in rule.slots):
            continue
        lost = missed(recipe, read) if recipe else {}
        made = defaultdict(int)
        for key, amount in rule.outputs:
            made[key] += amount
        for key, amount in made.items():
            amount -= lost.get(key, 0)
            if amount > 0.0001 and not key.startswith("@"):
                yield rule.name, effort(recipe) if recipe else WORK, inputs, key, amount


def costs(raw, priced):
    """Returns {key: cost of one} for everything that can be made from the raw values, and
    {key: name of its cheapest recipe}."""
    # Names alone decide the order, so that two boots of one pack give the same prices.
    priced = sorted(((name, total, sorted(inputs, key=lambda slot: (sorted(slot.options), slot.amount)), key, amount)
                     for name, total, inputs, key, amount in priced), key=lambda rule: (rule[0], rule[3], rule[4]))
    users = defaultdict(list)
    for index, (_, _, inputs, _, _) in enumerate(priced):
        for slot in inputs:
            for option in slot.options:
                users[option].append(index)
    cost, recipe, changes = dict(raw), {}, defaultdict(int)
    waiting = deque(range(len(priced)))
    queued = set(waiting)
    while waiting:
        index = waiting.popleft()
        queued.discard(index)
        name, total, inputs, key, amount = priced[index]
        if key in raw:
            continue
        for slot in inputs:
            known = [cost[option] for option in slot.options if option in cost]
            if not known and not slot.options[0].startswith("@"):
                break
            total += min(known, default=0) * slot.amount
        else:
            if total / amount < cost.get(key, float("inf")) * 0.999:
                cost[key] = total / amount
                recipe[key] = name
                changes[key] += 1
                if changes[key] > MAX_CHANGES:
                    raise ValueError(f"a recipe loop makes {key} out of nothing")
                fresh = [user for user in users[key] if user not in queued]
                waiting.extend(fresh)
                queued.update(fresh)
    return cost, recipe

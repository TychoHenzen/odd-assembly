"""Generates the FTB Quests files in config/ftbquests/quests from the Python data
in scripts/quests/chapters/.

Edit the chapter modules, never the generated files: a run overwrites every
quest file, so edits made with the in-game quest editor are lost unless they are
moved into the modules first. chapters/__init__.py lists the chapters and their
order, and quest_data.py documents what a quest can hold. shop.py adds the shop chapters
and the coin rewards, with prices that prices.py works out from values.py and the recipes.

The run checks everything first, against the item and fluid IDs that the test
server exported. When it finds a problem it writes nothing and exits with 1.
Usage: python scripts/quests/gen_quests.py <repo root>
"""
import hashlib
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]

import chapters as book  # noqa: E402
import prices  # noqa: E402
import shop  # noqa: E402
from checks.exports import load_exports  # noqa: E402
from layout import layout_problems  # noqa: E402
from quest_data import SHAPES, command  # noqa: E402


SPAWN_EXPANSION_QUESTS = {
    ("steam", "boiler"): "steam",
    ("lv", "power"): "lv",
    ("mv", "mv_power"): "mv",
    ("hv", "stainless"): "hv",
}


def is_coin_reward(entry):
    return entry["type"] == "item" and entry["item"].startswith("odd:") and entry["item"].endswith("_coin")


def expansion_quest(chapter, key, quests):
    matching = [entry for entry in quests if entry["key"] == key]
    if len(matching) != 1:
        raise ValueError(f"{chapter}/{key}: expected one spawn expansion quest, found {len(matching)}")
    return matching[0]


def team_coin_claim(coins, quest_name, tier):
    if not coins or not all(entry["team"] for entry in coins):
        raise ValueError(f"{quest_name}: expected generated team coin rewards")
    claim = command(f"/execute as {{p}} run odd_spawn_claim {tier}")
    return {**claim, "team": True}


def with_expansion_reward(rewards, quest_name, tier):
    others = [entry for entry in rewards if not is_coin_reward(entry)]
    coins = [entry for entry in rewards if is_coin_reward(entry)]
    return [*others, team_coin_claim(coins, quest_name, tier)]


def add_spawn_expansion_rewards(modules):
    """Make each named tier reward grant its coins and expand the boundary in one claim."""
    for (chapter, key), tier in SPAWN_EXPANSION_QUESTS.items():
        if chapter not in modules:
            continue
        quest = expansion_quest(chapter, key, modules[chapter].QUESTS)
        quest["rewards"] = with_expansion_reward(quest["rewards"], f"{chapter}/{key}", tier)


def qid(*parts):
    # Stable 16-hex IDs, so a rerun does not reset the progress players have made.
    # FTB Quests reads an ID as a signed number. It cannot read one that starts with 8
    # to F, so it gives that quest a random ID on every load and drops the dependencies
    # on it. Clearing the top bit keeps every ID in the range that it can read.
    number = int(hashlib.md5("/".join(parts).encode()).hexdigest()[:16], 16)
    return f"{number & 0x7FFF_FFFF_FFFF_FFFF:016X}"


def part_id(chapter, quest, kind, index):
    # The first task keeps the ID from when a quest could only have one.
    number = [str(index)] if index or kind != "task" else []
    return qid(chapter, quest["key"], kind, *number)


def text_snbt(value):
    return json.dumps(value, ensure_ascii=False)


def fields_snbt(fields):
    return "{ " + ", ".join(f"{name}: {value}" for name, value in sorted(fields.items())) + " }"


def dependency(chapter, name):
    """Turns "key" or "chapter/key" into (chapter, key)."""
    if "/" in name:
        return tuple(name.split("/", 1))
    return chapter, name


def task_snbt(chapter, quest, index):
    task = quest["tasks"][index]
    fields = {"id": text_snbt(part_id(chapter, quest, "task", index)), "type": text_snbt(task["type"])}
    if task["type"] == "item":
        fields["item"] = text_snbt(task["item"])
        if task["count"] > 1:
            fields["count"] = f"{task['count']}L"
        if task["consume"]:
            fields["consume_items"] = "true"
    elif task["type"] == "fluid":
        fields.update(fluid=text_snbt(task["fluid"]), amount=f"{task['amount']}L")
    return fields_snbt(fields)


def reward_snbt(chapter, quest, index):
    given = quest["rewards"][index]
    fields = {"id": text_snbt(part_id(chapter, quest, "reward", index)), "type": text_snbt(given["type"])}
    if given["type"] == "item":
        fields["item"] = text_snbt(given["item"])
        if given["count"] > 1:
            fields["count"] = str(given["count"])
    else:
        # Without elevate_perms the command fails for players who are not operators.
        fields.update(command=text_snbt(given["command"]), elevate_perms="true")
    if given.get("team"):
        fields["team_reward"] = "true"
    return fields_snbt(fields)


def choice_snbt(chapter, quest):
    """One reward that lets the player pick from a list. Its table lives inside the quest."""
    entries = " ".join(fields_snbt({"item": text_snbt(given["item"]), "count": str(given["count"]), "type": '"item"'})
                       for given in quest["choice"])
    table = fields_snbt({"loot_size": "1", "rewards": f"[{entries}]", "title": text_snbt("Pick one")})
    return fields_snbt({"id": text_snbt(part_id(chapter, quest, "choice", 0)), "type": '"choice"',
                        "table_id": "-1L", "table_data": table})


def quest_snbt(chapter, quest):
    fields = {
        "id": text_snbt(qid(chapter, quest["key"])),
        "tasks": "[" + " ".join(task_snbt(chapter, quest, i) for i in range(len(quest["tasks"]))) + "]",
        "title": text_snbt(quest["title"]),
        "x": f"{float(quest['x'])}d",
        "y": f"{float(quest['y'])}d",
    }
    if quest["after"]:
        ids = [text_snbt(qid(*dependency(chapter, name))) for name in quest["after"]]
        fields["dependencies"] = "[" + " ".join(ids) + "]"
    if quest["text"]:
        fields["description"] = "[" + ' "" '.join(text_snbt(line) for line in quest["text"]) + "]"
    rewards = [reward_snbt(chapter, quest, i) for i in range(len(quest["rewards"]))]
    if quest["choice"]:
        rewards.append(choice_snbt(chapter, quest))
    if rewards:
        fields["rewards"] = "[" + " ".join(rewards) + "]"
    if quest["icon"]:
        fields["icon"] = text_snbt(quest["icon"])
    if quest["repeat"]:
        fields["can_repeat"] = "true"
    if quest["cooldown"]:
        fields["repeat_cooldown"] = str(quest["cooldown"])
    if quest["any_of"]:
        fields["dependency_requirement"] = text_snbt("one_completed")
    if quest["subtitle"]:
        fields["subtitle"] = text_snbt(quest["subtitle"])
    if quest["shape"]:
        fields["shape"] = text_snbt(quest["shape"])
    if quest["size"]:
        fields["size"] = f"{float(quest['size'])}d"
    if quest["hide_lines"]:
        fields["hide_dependency_lines"] = "true"
    if quest["optional"]:
        fields["optional"] = "true"
    if quest["hidden"]:
        fields["hide_until_deps_complete"] = "true"
    return ["\t\t{"] + [f"\t\t\t{name}: {value}" for name, value in sorted(fields.items())] + ["\t\t}"]


def chapter_snbt(index, key, module):
    lines = ["{",
             "\tdefault_hide_dependency_lines: false",
             '\tdefault_quest_shape: ""',
             f"\tfilename: {text_snbt(key)}",
             f'\tgroup: "{qid("group", module.GROUP)}"',
             f"\ticon: {text_snbt(module.ICON)}",
             f'\tid: "{qid("chapter", key)}"',
             f"\torder_index: {index}",
             *(['\tprogression_mode: "linear"'] if getattr(module, "LINEAR", False) else []),
             "\tquest_links: [ ]",
             "\tquests: ["]
    for quest in module.QUESTS:
        lines += quest_snbt(key, quest)
    return "\n".join(lines + ["\t]", f"\ttitle: {text_snbt(module.TITLE)}", "}", ""])


def groups_snbt():
    entries = [f'\t\t{{ id: "{qid("group", key)}", title: {text_snbt(title)} }}\n' for key, title in book.GROUPS]
    return "{\n\tchapter_groups: [\n" + "".join(entries) + "\t]\n}\n"


def find_cycle(graph):
    """Returns one quest that depends on itself, directly or through others."""
    done = set()

    def visit(node, path):
        if node in path:
            return node
        if node in done:
            return None
        for following in graph.get(node, ()):
            found = visit(following, path | {node})
            if found:
                return found
        done.add(node)
        return None

    for node in graph:
        found = visit(node, frozenset())
        if found:
            return found
    return None


def quest_problems(where, quest, exports):
    if not quest["tasks"]:
        yield f"{where}: has no task"
    if quest["cooldown"] and not quest["repeat"]:
        yield f"{where}: has a cooldown but is not a repeat quest"
    if quest["hidden"] and not quest["after"]:
        yield f"{where}: is hidden but depends on nothing"
    if quest["any_of"] and len(quest["after"]) < 2:
        yield f"{where}: offers a choice of routes but depends on fewer than two quests"
    if quest["shape"] and quest["shape"] not in SHAPES:
        yield f"{where}: unknown shape {quest['shape']}"
    if len(quest["choice"]) == 1:
        yield f"{where}: offers a choice of one reward"
    if not quest["text"] and not quest["repeat"]:
        yield f"{where}: has no text, so it teaches nothing"
    items = [entry["item"] for entry in quest["tasks"] + quest["rewards"] + quest["choice"] if entry["type"] == "item"]
    for item in items + ([quest["icon"]] if quest["icon"] else []):
        if item not in exports.items:
            yield f"{where}: unknown item {item}"
    for task in quest["tasks"]:
        if task["type"] == "fluid" and task["fluid"] not in exports.fluids:
            yield f"{where}: unknown fluid {task['fluid']}"
    for entry in quest["tasks"] + quest["rewards"]:
        if entry.get("count", 1) < 1 or entry.get("amount", 1) < 1:
            yield f"{where}: has a count or amount below 1"


def find_problems(modules, exports):
    problems = []
    groups = {key for key, _ in book.GROUPS}
    quests = {(key, quest["key"]): quest for key, module in modules.items() for quest in module.QUESTS}
    files = {name[:-3] for name in os.listdir(os.path.join(HERE, "chapters")) if name.endswith(".py")} - {"__init__"}
    problems += [f"{name}.py is not listed in chapters/__init__.py" for name in sorted(files - set(book.CHAPTERS))]
    if len(set(book.CHAPTERS)) != len(book.CHAPTERS):
        problems.append("chapters/__init__.py lists a chapter twice")
    if book.BOOK_ICON not in exports.items:
        problems.append(f"unknown item {book.BOOK_ICON} as the icon of the quest book")
    for key, module in modules.items():
        if module.GROUP not in groups:
            problems.append(f"{key}: unknown chapter group {module.GROUP}")
        if module.ICON not in exports.items:
            problems.append(f"{key}: unknown item {module.ICON} as the chapter icon")
        names = [quest["key"] for quest in module.QUESTS]
        problems += [f"{key}/{name}: this key is used twice" for name in sorted(set(names)) if names.count(name) > 1]
    graph = {}
    for (chapter, name), quest in quests.items():
        problems += quest_problems(f"{chapter}/{name}", quest, exports)
        graph[chapter, name] = [dependency(chapter, other) for other in quest["after"]]
        problems += [f"{chapter}/{name}: unknown dependency {'/'.join(other)}"
                     for other in graph[chapter, name] if other not in quests]
    problems += layout_problems(modules)
    looping = find_cycle(graph)
    if looping:
        problems.append(f"{'/'.join(looping)}: depends on itself")
    return problems


def main(root):
    exports = load_exports(root)
    modules = {key: importlib.import_module(f"chapters.{key}") for key in book.CHAPTERS}
    money = prices.Prices(prices.item_costs(exports), prices.coin_chain(root))
    stalls, problems = shop.build(modules, money)
    problems += shop.unsold_problems(modules)
    problems += [*money.problems(), *shop.add_rewards(modules, money)]
    modules.update(stalls)
    problems += find_problems(modules, exports)
    files = {}
    if not problems:
        add_spawn_expansion_rewards(modules)
        files = {"data.snbt": book.BOOK, "chapter_groups.snbt": groups_snbt()}
        for index, (key, module) in enumerate(modules.items()):
            files[f"chapters/{key}.snbt"] = chapter_snbt(index, key, module)
        # Other characters get corrupted on the way to the game, so quests stay ASCII.
        problems = [f"{name}: contains non-ASCII text" for name, text in files.items() if not text.isascii()]
    print("quests:", sum(len(module.QUESTS) for module in modules.values()), "chapters:", len(modules))
    if problems:
        print("\n".join(problems))
        print(f"FAIL: {len(problems)} problems, so no quest file was written")
        return 1

    out = os.path.join(root, "config", "ftbquests", "quests")
    os.makedirs(os.path.join(out, "chapters"), exist_ok=True)
    for name in os.listdir(os.path.join(out, "chapters")):
        if f"chapters/{name}" not in files:
            print(f"deleting chapters/{name}, which no chapter module generates")
            os.remove(os.path.join(out, "chapters", name))
    for name, text in files.items():
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as file:
            file.write(text)
    print(f"PASS: wrote {len(files)} files")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))

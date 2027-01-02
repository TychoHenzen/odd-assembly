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
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]

import chapters as book  # noqa: E402
import prices  # noqa: E402
import shop  # noqa: E402
from checks.exports import load_exports  # noqa: E402
from layout import layout_problems  # noqa: E402
from quest_ids import dependency, qid  # noqa: E402,F401
from chapter_serialization import chapter_snbt, groups_snbt  # noqa: E402
from relax_layout import apply_compact_layouts  # noqa: E402
from quest_data import SHAPES  # noqa: E402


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


def generated_files(modules):
    files = {"data.snbt": book.BOOK, "chapter_groups.snbt": groups_snbt(book.GROUPS)}
    for index, (key, module) in enumerate(modules.items()):
        files[f"chapters/{key}.snbt"] = chapter_snbt(index, key, module)
    return files


def write_files(root, files):
    output = os.path.join(root, "config", "ftbquests", "quests")
    os.makedirs(os.path.join(output, "chapters"), exist_ok=True)
    for name in os.listdir(os.path.join(output, "chapters")):
        if f"chapters/{name}" not in files:
            print(f"deleting chapters/{name}, which no chapter module generates")
            os.remove(os.path.join(output, "chapters", name))
    for name, text in files.items():
        with open(os.path.join(output, name), "w", encoding="utf-8", newline="\n") as file:
            file.write(text)


def main(root):
    exports = load_exports(root)
    modules = {key: importlib.import_module(f"chapters.{key}") for key in book.CHAPTERS}
    apply_compact_layouts(modules)
    money = prices.Prices(prices.item_costs(exports), prices.coin_chain(root, "odd:titanium_coin"))
    stalls, problems = shop.build(modules, money)
    problems += shop.unsold_problems(modules)
    problems += money.problems()
    problems += shop.add_rewards(modules, money)
    modules.update(stalls)
    problems += find_problems(modules, exports)
    print("quests:", sum(len(module.QUESTS) for module in modules.values()), "chapters:", len(modules))
    if problems:
        print("\n".join(problems))
        print(f"FAIL: {len(problems)} problems, so no quest file was written")
        return 1
    files = generated_files(modules)
    problems = [f"{name}: contains non-ASCII text" for name, text in files.items() if not text.isascii()]
    if problems:
        print("\n".join(problems))
        print(f"FAIL: {len(problems)} problems, so no quest file was written")
        return 1
    write_files(root, files)
    print(f"PASS: wrote {len(files)} files")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))

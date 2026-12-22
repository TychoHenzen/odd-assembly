"""Finds IDs in KubeJS scripts and quest files that do not exist in the exports.

Every string in a script that looks like an ID has to be an item, block or fluid.
The text just before the string can say that it is something else:

    {id: 'x'}                    a recipe that existed before the scripts ran
    .id('x')                     a recipe that exists now
    event.recipes.mod.type('x')  the ID of a new GregTech recipe
    {type: 'x'}                  a recipe type
    '#x' or tag('x')             a tag

Where that is not enough, a comment sets the kind for the lines below it, up to a
"check_pack: end" comment: "check_pack: recipes", "check_pack: types", "check_pack:
tags" or, for sounds, dimensions and the like, "check_pack: ignore".
"""
import os
import re

import snbt

_JS_TOKEN = re.compile(
    r"""(?P<comment>//[^\n]*|/\*.*?\*/)|(?P<text>'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*")|(?P<template>`(?:[^`\\]|\\.)*`)""",
    re.S)
_ID = re.compile(r"(?:\d+x )?(#?)([a-z0-9_.-]+:[a-z0-9_./-]+)(?: \d+)?")
_MARKER = re.compile(r"check_pack:\s*(\w+)")
_KINDS = ("recipes", "types", "tags", "ignore", "end")
# What the code before a string says about it.
_BEFORE = [
    ("new recipe", re.compile(r"\.id\(\s*$")),
    ("machine recipe", re.compile(r"\.recipes\s*\.\s*(\w+)\s*\.\s*(\w+)\(\s*$")),
    ("old recipe", re.compile(r"\bid\s*:\s*(?:\[[^\]]*)?$")),
    ("types", re.compile(r"\btype\s*:\s*(?:\[[^\]]*)?$")),
    ("tags", re.compile(r"(?:\btag\s*:|\btag\(|\bTag\.of\()\s*$")),
    # The tag event names the tag first and its members after it.
    ("tags", re.compile(r"\bevent\.(?:add|remove|removeAll|get)\(\s*$")),
    ("ignore", re.compile(r"\b(?:dimension|biome|sound|research|researchId)\(\s*$")),
]


class References:
    def __init__(self, exports):
        self.exports = exports
        self.things = exports.items | exports.blocks | exports.fluids
        self.tags = exports.item_tags.keys() | exports.block_tags.keys() | exports.fluid_tags.keys()
        self.recipes = {recipe["id"] for recipe in exports.recipes}
        self.problems = []
        # Template strings that build an ID, which only the server boot can check.
        self.unchecked = 0

    def check_scripts(self, folder):
        for path, name in _files(folder, ".js"):
            with open(path, encoding="utf-8") as file:
                self.check_script(name, file.read())

    def check_script(self, name, source):
        section = None
        for token in _JS_TOKEN.finditer(source):
            line = source.count("\n", 0, token.start()) + 1
            if token["comment"]:
                marker = _MARKER.search(token["comment"])
                if marker and marker[1] not in _KINDS:
                    self.problems.append(f"{name}:{line}: unknown marker check_pack: {marker[1]}")
                elif marker:
                    section = None if marker[1] == "end" else marker[1]
            elif token["template"]:
                self.unchecked += ":" in token["template"] and "${" in token["template"]
            else:
                match = _ID.fullmatch(token["text"][1:-1])
                if match:
                    before = source[max(0, token.start() - 400):token.start()]
                    problem = self._judge(match[2], bool(match[1]), section, before)
                    if problem:
                        self.problems.append(f"{name}:{line}: {problem}")

    def _judge(self, name, hash_mark, section, before):
        kind, match = section, None
        if hash_mark:
            kind = "tags"
        elif not kind:
            for kind, pattern in _BEFORE:
                match = pattern.search(before)
                if match:
                    break
            else:
                kind = "thing"
            if kind == "tags" and "event." in match[0]:
                # event.remove('x') in a recipe script takes an item, so accept both.
                kind = "thing" if name in self.things else "tags"
        if kind == "ignore":
            return None
        if kind == "types":
            return None if name in self.exports.recipe_types else f"unknown recipe type {name}"
        if kind == "tags":
            return None if name in self.tags else f"unknown tag {name}"
        if kind == "new recipe":
            # GregTech puts the machine's name in front of the path.
            path = name.partition(":")
            known = name in self.recipes or any(
                recipe.startswith(path[0] + ":") and recipe.endswith("/" + path[2]) for recipe in self.recipes)
            return None if known else f"the recipe {name} is missing from the game, so it failed to load"
        if kind == "machine recipe":
            if name in self.things:
                return None
            namespace, _, path = name.partition(":")
            made = f"{namespace}:{match[2]}/{path}"
            return None if made in self.recipes else f"the recipe {made} is missing from the game, so it failed to load"
        if kind == "old recipe" or kind == "recipes":
            known = name in self.recipes or name in self.exports.removed_recipe_ids
            return None if known else f"names the recipe {name}, which never existed"
        if name in self.things:
            return None
        hint = " (there is a recipe with this ID; see scripts/checks/references.py)" if name in self.recipes else ""
        return f"unknown item, block or fluid {name}{hint}"

    def failed_removals(self):
        """Recycling recipes that a script removed but that GregTech generated again. Other
        recipes that came back under the same ID are replacements that a script added."""
        return sorted(recipe["id"] for recipe in self.exports.recipes
                      if recipe["id"] in self.exports.removed_recipe_ids
                      and recipe["json"].get("category", "").endswith("_recycling"))


def read_quests(folder):
    """Returns the parsed quest files by name."""
    quests = {}
    for path, name in _files(folder, ".snbt"):
        with open(path, encoding="utf-8") as file:
            try:
                quests[name] = snbt.parse(file.read())
            except (ValueError, IndexError) as error:
                raise SystemExit(f"FAIL: {name}: {error}")
    return quests


def quest_tasks(quests):
    """Yields (chapter, title, key) for every item and fluid that a quest asks for."""
    for data in sorted(quests.values(), key=lambda data: data.get("order_index", 0)):
        for quest in data.get("quests", ()):
            for task in quest.get("tasks", ()):
                if task.get("type") == "item":
                    yield data["filename"], quest.get("title", quest["id"]), _stack_id(task["item"])
                elif task.get("type") == "fluid":
                    yield data["filename"], quest.get("title", quest["id"]), "fluid:" + task["fluid"]


def quest_problems(quests, exports):
    ids = [quest["id"] for data in quests.values() for quest in data.get("quests", ())]
    for name, data in quests.items():
        for key, value in _walk(data):
            if key in ("item", "icon"):
                item = _stack_id(value)
                if item not in exports.items and not item.endswith(".png"):
                    yield f"{name}: unknown item {item}"
            elif key == "fluid" and value not in exports.fluids:
                yield f"{name}: unknown fluid {value}"
            elif key == "id" and not re.fullmatch("[0-7][0-9A-F]{15}", value):
                yield f"{name}: FTB Quests cannot read the ID {value} and would replace it with a random one"
            elif key == "dependencies":
                yield from (f"{name}: unknown dependency {other}" for other in value if other not in ids)
    yield from (f"the quest ID {quest} is used twice" for quest in sorted(set(ids)) if ids.count(quest) > 1)


def _stack_id(value):
    return value["id"] if isinstance(value, dict) else value


def _walk(data):
    if isinstance(data, dict):
        for key, value in data.items():
            yield key, value
            if key not in ("item", "icon"):
                yield from _walk(value)
    elif isinstance(data, list):
        for value in data:
            yield from _walk(value)


def _files(folder, extension):
    for directory, _, names in sorted(os.walk(folder)):
        for name in sorted(names):
            if name.endswith(extension):
                path = os.path.join(directory, name)
                yield path, os.path.relpath(path, os.path.dirname(folder)).replace(os.sep, "/")

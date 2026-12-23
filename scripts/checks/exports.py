"""Loads the data that scripts/test-kubejs/ exports on every test server boot."""
import json
import os
import sys

EXPORT_DIR = os.path.join(".run", "server", "kubejs", "exported")


class Exports:
    def __init__(self, root):
        self.folder = os.path.join(root, EXPORT_DIR)
        self.items = set(self._read("item_ids")["ids"])
        blocks = self._read("block_ids")
        self.blocks = set(blocks["ids"])
        # Blocks whose item has another ID, such as redstone_wire and its redstone.
        self.block_items = blocks["items"]
        fluids = self._read("fluid_ids")
        self.fluids = set(fluids["ids"])
        self.buckets = fluids["buckets"]
        self.item_tags = self._read("item_tags")["tags"]
        self.fluid_tags = self._read("fluid_tags")["tags"]
        self.block_tags = self._read("block_tags")["tags"]

    def load_recipes(self):
        """Loads the large files, which only check_pack.py needs."""
        exported = self._read("recipes")
        self.recipes = exported["recipes"]
        self.unwritten_recipes = exported["missing"]
        self.removed_recipe_ids = set(self._read("removed_recipe_ids")["ids"])
        self.gregtech = self._read("gt_machines")
        self.recipe_types = set(self._read("recipe_type_ids")["ids"])
        self.recipe_types |= {entry["id"] for entry in self.gregtech["recipe_types"]}

    def saved_at(self):
        return os.path.getmtime(os.path.join(self.folder, "recipes.json"))

    def _read(self, name):
        with open(os.path.join(self.folder, name + ".json"), encoding="utf-8") as file:
            return in_order(json.load(file))


def in_order(data):
    """Sorts everything that has a name. The server exports in another order after each boot, and
    prices depend on the order in which ties are found."""
    if isinstance(data, dict):
        return {key: in_order(data[key]) for key in sorted(data)}
    if isinstance(data, list):
        return sort_named([in_order(entry) for entry in data])
    return data


def sort_named(entries):
    if all(isinstance(entry, dict) and "id" in entry for entry in entries):
        return sorted(entries, key=lambda entry: entry["id"])
    return entries


def load_exports(root):
    try:
        return Exports(root)
    except FileNotFoundError as error:
        sys.exit(f"FAIL: {error.filename} is missing. Run scripts/test-server.ps1 first, which writes it.")

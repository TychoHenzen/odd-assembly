"""Rechiseled and its Create addon. A chisel turns a block into another variant
of the same group. Rechiseled reads its groups from data files, not from the
recipe manager, so the export holds none of them. The groups of the pack itself
are read from the files in kubejs/data/*/chiseling_recipes. The groups that the
mod ships hold only decorative blocks. The recipes for the chisel and the
mechanical chisel are ordinary crafting recipes."""
import glob
import itertools
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHISEL, MECHANICAL = "rechiseled:chisel", "rechiseledcreate:mechanical_chisel"


def block_id(entry):
    """An entry of a chiseling file is a block ID, or an object that holds one."""
    if isinstance(entry, str):
        return entry
    return entry["block"]


def pack_groups(root=ROOT):
    """Each group of the pack's chiseling files, as a list of block IDs."""
    pattern = os.path.join(root, "kubejs", "data", "*", "chiseling_recipes", "*.json")
    for path in sorted(glob.glob(pattern)):
        with open(path, encoding="utf-8") as file:
            entries = json.load(file)["entries"]
        yield [block_id(entry) for entry in entries]


def pairs(groups):
    """Each block of a group, with every other block of the same group."""
    for group in groups:
        for block, other in itertools.product(group, repeat=2):
            if other != block:
                yield block, other


def actions(groups):
    """The chisel, and the mechanical chisel with its filter on one variant,
    turn each block of a group into every other block of it. The mechanical
    chisel needs a turning shaft."""
    for block, other in pairs(groups):
        # The names start with "odd:" for --factory, which counts the
        # pack's own crafts.
        name = other.split(":")[-1]
        yield f"odd:chisel/{name}", [block, "!" + CHISEL], [other]
        yield (f"odd:mechanical_chisel/{name}",
               [block, "!" + MECHANICAL, "!@rotation"], [other])


ACTIONS = list(actions(pack_groups()))
ADAPTERS = {}
IGNORED = set()

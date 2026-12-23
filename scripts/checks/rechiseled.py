"""Rechiseled and its Create addon. A chisel turns a block into another variant
of the same group. Rechiseled reads its groups from data files, not from the
recipe manager, so the export holds none of them. The groups of the pack itself
are read from the files in kubejs/data/*/chiseling_recipes. The groups that the
mod ships hold only decorative blocks. The recipes for the chisel and the
mechanical chisel are ordinary crafting recipes."""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHISEL, MECHANICAL = "rechiseled:chisel", "rechiseledcreate:mechanical_chisel"


def pack_groups(root=ROOT):
    """Each group of the pack's chiseling files, as a list of block IDs."""
    pattern = os.path.join(root, "kubejs", "data", "*", "chiseling_recipes", "*.json")
    for path in sorted(glob.glob(pattern)):
        with open(path, encoding="utf-8") as file:
            entries = json.load(file)["entries"]
        yield [entry if isinstance(entry, str) else entry["block"] for entry in entries]


def actions(groups):
    """The chisel, and the mechanical chisel with its filter on one variant,
    turn each block of a group into every other block of it. The mechanical
    chisel needs a turning shaft."""
    for group in groups:
        for block in group:
            for other in group:
                if other == block:
                    continue
                # The names start with "odd:" for --factory, which counts the
                # pack's own crafts.
                name = other.split(":")[-1]
                yield f"odd:chisel/{name}", [block, "!" + CHISEL], [other]
                yield (f"odd:mechanical_chisel/{name}",
                       [block, "!" + MECHANICAL, "!@rotation"], [other])


ACTIONS = list(actions(pack_groups()))
ADAPTERS = {}
IGNORED = set()

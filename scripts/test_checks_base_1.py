# ruff: noqa: F401,F403,F405
from test_hv import COIN_CHAIN

"""Tests for the checking tools. They need no server export.

Usage: python scripts/test_checks.py [--offline]
"""

import collections
import contextlib
import importlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import types
import unittest
from typing import NamedTuple
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "quests")]
import check_pack  # noqa: E402
import gen_fields  # noqa: E402
import chapters as book  # noqa: E402
import gen_quests  # noqa: E402
import goods  # noqa: E402
import layout  # noqa: E402
import shop  # noqa: E402
import snbt  # noqa: E402
from checks import costs  # noqa: E402
from checks.adapter import Context  # noqa: E402
from checks import coil, essentials, exports, factory, gates, graph  # noqa: E402
from checks import insulator, lychee, needs, questbook, rechiseled  # noqa: E402
from checks import stations, waits  # noqa: E402
from checks.gregtech import GregTech  # noqa: E402
from checks.recipes import ADAPTERS  # noqa: E402
from checks.references import References, quest_problems, read_quests  # noqa: E402
from checks.rules import Reader, Rule, Slot, UnknownIngredient, need  # noqa: E402
from checks.solver import ENDLESS, Solver  # noqa: E402
from prices import Prices  # noqa: E402
from quest_data import check, command, fluid, gate, item, quest, reward  # noqa: E402


def world_sites():
    """Loads scripts/test-turtles/sites.py and builds the sites of the world test. Returns (module, built)."""
    spec = importlib.util.spec_from_file_location("sites", os.path.join(HERE, "test-turtles", "sites.py"))
    sites = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sites)
    built = sites.Sites()
    sites.world(built)
    return sites, built


def server_scripts():
    """Maps the file name of each KubeJS server script to its text."""
    folder = os.path.join(os.path.dirname(HERE), "kubejs", "server_scripts")
    scripts = {}
    for name in sorted(os.listdir(folder)):
        if name.endswith(".js"):
            with open(os.path.join(folder, name), newline="") as file:
                scripts[name] = file.read()
    return scripts


def fake_exports():
    return types.SimpleNamespace(
        items={"a:dirt", "a:stone", "a:hammer"},
        blocks={"a:stone"},
        fluids={"a:water"},
        item_tags={"a:rocks": ["a:stone"]},
        block_tags={},
        fluid_tags={},
        recipes=[
            {"id": "a:stone_recipe", "json": {}},
            {"id": "odd:macerator/new", "json": {}},
            {"id": "a:macerate_stone", "json": {"category": "gtceu:macerator_recycling"}},
        ],
        removed_recipe_ids={"a:old", "a:stone_recipe", "a:macerate_stone"},
        recipe_types={"a:crushing"},
    )


COINS = [("a:small", 1), ("a:middle", 10), ("a:big", 100)]


def rule(name, wants, makes):
    return Rule(name, [need(want) for want in wants], [(makes, 1)])


COIL_START = ("a:lightning_rod", "a:rod", "a:plate", "@run:gtceu:polarizer:1")
HV_POLARIZER = "@run:gtceu:polarizer:3"

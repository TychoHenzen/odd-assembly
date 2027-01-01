"""Regression coverage for the ten compact planar quest chapters."""
import copy
import re
import unittest
from pathlib import Path
from types import SimpleNamespace

from chapters import blood, botania, electronics, hv, island, lv, miniature, mv, odd2, pocket, sifting, steam
from layout import chapter_problems, same_chapter_lines
from gen_quests import qid
from relax_geometry import roomy
from relax_layout import apply_compact_layouts, propose


CHAPTERS = (
    ("island", island),
    ("sifting", sifting),
    ("lv", lv),
    ("hv", hv),
    ("odd2", odd2),
    ("miniature", miniature),
    ("electronics", electronics),
    ("pocket", pocket),
    ("botania", botania),
    ("blood", blood),
)


class Issue99LayoutTests(unittest.TestCase):
    def test_compact_chapters_have_clear_aligned_visible_planar_layouts(self):
        for key, source in CHAPTERS:
            with self.subTest(chapter=key):
                result = propose(key, source)
                quests = [dict(quest, x=position[0], y=position[1])
                          for quest in source.QUESTS
                          for position in [result["positions"][quest["key"]]]]
                chapter = SimpleNamespace(QUESTS=quests, SOFT_DIRECTION=True)
                edges = same_chapter_lines(key, chapter)
                measurements = result["measurements"]["after"]

                self.assertEqual(list(chapter_problems(key, chapter)), [])
                self.assertTrue(roomy(quests, edges, None))
                self.assertEqual(measurements["hidden_line_count"], 0)
                self.assertGreaterEqual(
                    measurements["edge_angle_counts"]["axis_aligned"]
                    + measurements["edge_angle_counts"]["diagonal_45_degree"],
                    len(edges) / 2,
                )
                self.assertGreaterEqual(measurements["minimum_icon_clearance"], 0.25 - 1e-9)
                self.assertEqual(result, propose(key, source))

    def test_blood_magic_keeps_its_compact_longest_edge(self):
        result = propose("blood", blood)
        self.assertLessEqual(result["measurements"]["after"]["edge_lengths"]["longest"], 3.02)

    def test_generated_quest_files_use_the_measured_coordinates(self):
        repository = Path(__file__).resolve().parents[2]
        generated = repository / "config" / "ftbquests" / "quests" / "chapters"
        for key, source in CHAPTERS:
            with self.subTest(chapter=key):
                result = propose(key, source)
                text = (generated / f"{key}.snbt").read_text(encoding="utf-8")
                blocks = re.split(r"(?=^\t\t\{\n)", text, flags=re.MULTILINE)
                for quest in source.QUESTS:
                    quest_id = qid(key, quest["key"])
                    matching = [block for block in blocks if f'id: "{quest_id}"' in block]
                    self.assertEqual(len(matching), 1)
                    position = result["positions"][quest["key"]]
                    for axis in ("x", "y"):
                        expected = f'{float(position[0 if axis == "x" else 1])}d'
                        self.assertRegex(matching[0], rf"(?m)^\s*{axis}: {re.escape(expected)}$")

    def test_generator_applies_only_opted_in_coordinates_and_preserves_quest_data(self):
        modules = {
            key: SimpleNamespace(
                QUESTS=copy.deepcopy(source.QUESTS),
                COMPACT_LAYOUT=getattr(source, "COMPACT_LAYOUT", False),
                SOFT_DIRECTION=getattr(source, "SOFT_DIRECTION", False),
            )
            for key, source in (*CHAPTERS, ("steam", steam), ("mv", mv))
        }
        before = {
            key: copy.deepcopy(module.QUESTS)
            for key, module in modules.items()
        }
        expected = {
            key: propose(key, module)["positions"]
            for key, module in modules.items()
            if module.COMPACT_LAYOUT
        }

        apply_compact_layouts(modules)

        for key, module in modules.items():
            for quest, original in zip(module.QUESTS, before[key], strict=True):
                self.assertEqual(
                    {field: value for field, value in quest.items() if field not in {"x", "y"}},
                    {field: value for field, value in original.items() if field not in {"x", "y"}},
                )
                if key in {chapter_key for chapter_key, _ in CHAPTERS}:
                    self.assertEqual([quest["x"], quest["y"]], expected[key][quest["key"]])
                else:
                    self.assertEqual((quest["x"], quest["y"]), (original["x"], original["y"]))

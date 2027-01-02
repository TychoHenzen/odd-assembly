"""Regression coverage for the ten compact planar quest chapters."""
import unittest
from pathlib import Path
from types import SimpleNamespace

from chapters import blood, botania, electronics, hv, island, lv, miniature, mv, odd2, pocket, sifting, steam
from layout import chapter_problems, same_chapter_lines
from relax_geometry import roomy
from relax_layout import propose
from test_issue99_helpers import assert_generated_coordinates, assert_generator_preserves_quest_data


CHAPTERS = (
    ("island", island), ("sifting", sifting), ("lv", lv), ("hv", hv), ("odd2", odd2),
    ("miniature", miniature), ("electronics", electronics), ("pocket", pocket),
    ("botania", botania), ("blood", blood),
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
                self.assertIs(result["measurements"]["before"]["planar"], True)
                self.assertIs(measurements["planar"], True)
                self.assertTrue(measurements["visible_crossing_free"])
                self.assertGreaterEqual(
                    measurements["edge_angle_counts"]["axis_aligned"]
                    + measurements["edge_angle_counts"]["diagonal_45_degree"],
                    len(edges) / 2,
                )
                self.assertGreaterEqual(measurements["minimum_icon_clearance"], 0.25 - 1e-9)
                self.assertEqual(result, propose(key, source))

    def test_hv_miniature_and_lv_keep_shorter_aligned_visible_routes(self):
        cases = (("hv", hv, 18, 7.2, 110), ("miniature", miniature, 16, 3.94, 85), ("lv", lv, 25, 5.65, 135))
        for key, source, preferred, longest, area in cases:
            with self.subTest(chapter=key):
                measured = propose(key, source)["measurements"]["after"]
                counts = measured["edge_angle_counts"]
                self.assertGreaterEqual(counts["axis_aligned"] + counts["diagonal_45_degree"], preferred)
                self.assertLessEqual(measured["edge_lengths"]["longest"], longest)
                self.assertLessEqual(measured["bounds"]["x"] * measured["bounds"]["y"], area)

    def test_blood_magic_keeps_its_compact_longest_edge(self):
        result = propose("blood", blood)
        self.assertLessEqual(result["measurements"]["after"]["edge_lengths"]["longest"], 3.02)

    def test_generated_quest_files_use_the_measured_coordinates(self):
        generated = Path(__file__).resolve().parents[2] / "config/ftbquests/quests/chapters"
        for key, source in CHAPTERS:
            with self.subTest(chapter=key):
                assert_generated_coordinates(self, generated, (key, source, propose(key, source)))

    def test_generator_applies_only_opted_in_coordinates_and_preserves_quest_data(self):
        assert_generator_preserves_quest_data(self, (*CHAPTERS, ("steam", steam), ("mv", mv)))

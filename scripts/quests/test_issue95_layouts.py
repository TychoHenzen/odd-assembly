"""Final AE2/EV layout and full-graph visibility evidence."""
import unittest
from pathlib import Path
from types import SimpleNamespace

from chapters import ae2, ev, mv, steam
from global_visibility import connected, global_visibility_problems, incoming, score, visible
from layout import chapter_problems, same_chapter_lines
from relax_geometry import roomy
from relax_layout import propose
from relax_report import report_metrics
from test_issue99_helpers import assert_generated_coordinates, assert_generator_preserves_quest_data
from visibility_proofs import GLOBAL_PROOFS


CASES = (("ae2", ae2, 32, 28, 11.35, 145), ("ev", ev, 24, 17, 9.0, 120))
BASELINE_EDGE_LENGTHS = {
    "ae2": {"longest": 16.225, "median": 3.743},
    "ev": {"longest": 12.176, "median": 4.809},
}


def proposed_module(source, positions):
    quests = [dict(q, x=positions[q["key"]][0], y=positions[q["key"]][1]) for q in source.QUESTS]
    return SimpleNamespace(QUESTS=quests, SOFT_DIRECTION=True)


class Issue95LayoutTests(unittest.TestCase):
    def test_real_layouts_are_compact_visible_and_deterministic(self):
        for name, source, count, preferred, longest, area in CASES:
            with self.subTest(chapter=name):
                result = propose(name, source)
                self.assertEqual(result, propose(name, source))
                chapter = proposed_module(source, result["positions"])
                self.assertEqual(list(chapter_problems(name, chapter)), [])
                lines = [line for line in same_chapter_lines(name, chapter) if line[2]]
                self.assertEqual(len(lines), count)
                self.assertTrue(roomy(chapter.QUESTS, lines, None))
                measured = result["measurements"]["after"]
                baseline = BASELINE_EDGE_LENGTHS[name]
                self.assertLess(measured["edge_lengths"]["longest"], baseline["longest"])
                self.assertLess(measured["edge_lengths"]["median"], baseline["median"])
                angles = measured["edge_angle_counts"]
                self.assertGreaterEqual(angles["axis_aligned"] + angles["diagonal_45_degree"], preferred)
                self.assertLessEqual(measured["edge_lengths"]["longest"], longest)
                self.assertLessEqual(measured["bounds"]["x"] * measured["bounds"]["y"], area)
                self.assertEqual(measured["component_sizes"], [len(source.QUESTS)])

    def test_ev_global_minimum_preserves_terrasteel_and_all_components(self):
        lines = same_chapter_lines("ev", ev)
        groups = incoming(lines)
        hidden = {q["key"] for q in ev.QUESTS if q["hide_lines"]}
        self.assertEqual(hidden, {"emitters_and_sensors"})
        self.assertEqual(score(groups, hidden), (4, 1))
        self.assertEqual(len(lines), 28)
        self.assertTrue(connected(visible(groups, ()), visible(groups, hidden)))
        proof = GLOBAL_PROOFS["ev"]
        self.assertEqual(list(global_visibility_problems(lines, hidden, proof)), [])

    def test_ev_certificate_requires_every_reachable_cheaper_state(self):
        lines = same_chapter_lines("ev", ev)
        hidden = {"emitters_and_sensors"}
        proof = GLOBAL_PROOFS["ev"]
        for missing in proof:
            reduced = {key: paths for key, paths in proof.items() if key != missing}
            self.assertTrue(list(global_visibility_problems(lines, hidden, reduced)))

    def test_actual_hidden_links_targets_and_nonplanarity_are_distinct(self):
        cases = (("steam", steam, 1, 1), ("mv", mv, 7, 3), ("ev", ev, 4, 1))
        for key, chapter, links, targets in cases:
            with self.subTest(chapter=key):
                report = propose(key, chapter)["measurements"]["after"]
                self.assertEqual(report["hidden_line_count"], links)
                self.assertEqual(report["hidden_target_count"], targets)
                self.assertIs(report["planar"], False)
                self.assertTrue(report["visible_crossing_free"])
        planar = propose("ae2", ae2)["measurements"]["after"]
        self.assertEqual(planar["hidden_line_count"], 0)
        self.assertEqual(planar["hidden_target_count"], 0)
        self.assertIs(planar["planar"], True)

    def test_hidden_or_crossing_drawing_without_matching_certificate_is_unknown(self):
        quests = [{"key": key, "x": x, "y": y, "size": 1} for key, x, y in
                  (("a", 0, 0), ("b", 2, 2), ("c", 0, 2), ("d", 2, 0))]
        edges = [(quests[0], quests[1], True), (quests[2], quests[3], False)]
        report = report_metrics(quests, edges, GLOBAL_PROOFS["ev"][()])
        self.assertIsNone(report["planar"])
        self.assertTrue(report["visible_crossing_free"])
        self.assertEqual(report["hidden_line_count"], 1)
        self.assertEqual(report["hidden_target_count"], 1)
        self.assertEqual(report["edge_lengths"]["total"], 2**1.5)

    def test_actual_generated_coordinates_and_source_data(self):
        generated = Path(__file__).resolve().parents[2] / "config/ftbquests/quests/chapters"
        for name, source, *_ in CASES:
            assert_generated_coordinates(self, generated, (name, source, propose(name, source)))
        assert_generator_preserves_quest_data(self, (("ae2", ae2), ("ev", ev)))

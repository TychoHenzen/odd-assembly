"""Regression cases for the opt-in geometry compactor."""
import copy
import unittest
from types import SimpleNamespace

from chapters import blood, mv, steam
from layout import chapter_problems, same_chapter_lines
from relax_geometry import roomy
from relax_layout import angle_penalty, cross_chapter_dependencies, propose, shared_rays
from relax_report import report_metrics


class RelaxLayoutTests(unittest.TestCase):
    def test_report_metrics_include_lengths_angles_components_and_spacing(self):
        quests = [
            {"key": "a", "x": 0, "y": 0, "size": 1},
            {"key": "b", "x": 4, "y": 0, "size": 1},
            {"key": "c", "x": 6, "y": 2, "size": 1},
            {"key": "d", "x": 9, "y": 3, "size": 1},
            {"key": "island", "x": 20, "y": 20, "size": 1},
        ]
        edges = [(quests[0], quests[1], True), (quests[1], quests[2], True),
                 (quests[2], quests[3], True)]

        report = report_metrics(quests, edges)

        self.assertAlmostEqual(report["median_visible_edge_length"], 10**0.5)
        self.assertEqual(report["component_sizes"], [4, 1])
        self.assertEqual(report["edge_angle_counts"], {
            "axis_aligned": 1, "diagonal_45_degree": 1, "arbitrary": 1,
        })
        self.assertEqual(report["edge_angle_shares"], {
            "axis_aligned": 1 / 3, "diagonal_45_degree": 1 / 3, "arbitrary": 1 / 3,
        })
        self.assertIn("minimum", report["nearest_neighbor_spacing"])
        self.assertIn("median", report["nearest_neighbor_spacing"])
        self.assertEqual(report["component_memberships"], [["a", "b", "c", "d"], ["island"]])
        self.assertEqual(report["edge_lengths"]["longest"], 4)
        self.assertEqual(report["within_10_degree_share"], 2 / 3)
        self.assertEqual(report["median_angular_deviation_degrees"], 0)
        self.assertEqual(report["minimum_icon_clearance"], 1)
        self.assertEqual(report["hidden_line_count"], 0)

    def test_cross_chapter_dependency_report_counts_external_groups(self):
        source = SimpleNamespace(QUESTS=[
            {"after": ["steam/one", "mv/two", "local"]},
            {"after": ["steam/three"]},
        ])

        self.assertEqual(cross_chapter_dependencies("mv", source), {"steam": 2})

    def test_blood_proposal_is_deterministic_and_leaves_valid_visible_layout(self):
        spread = SimpleNamespace(QUESTS=[dict(q, x=3 * q["x"], y=3 * q["y"]) for q in blood.QUESTS])
        original = copy.deepcopy(spread.QUESTS)
        result = propose("blood", spread)
        self.assertEqual(result, propose("blood", spread))
        self.assertEqual(spread.QUESTS, original)
        for before, after in zip(result["before"], result["after"], strict=True):
            self.assertLess(after, before)
        for q in original:
            q["x"], q["y"] = result["positions"][q["key"]]
        chapter = SimpleNamespace(QUESTS=original)
        self.assertFalse(any(q["hide_lines"] for q in original))
        self.assertEqual(list(chapter_problems("blood", chapter)), [])
        self.assertEqual(list(shared_rays(same_chapter_lines("blood", chapter))), [])

    def test_soft_direction_allows_vertical_and_backward_and_prefers_angles(self):
        quests = [
            {"key": "start", "x": 4, "y": 2, "size": 1, "after": [], "hide_lines": False},
            {"key": "mid", "x": 4, "y": 5, "size": 1, "after": ["start"], "hide_lines": False},
            {"key": "finish", "x": 1, "y": 5, "size": 1, "after": ["mid"], "hide_lines": False},
        ]
        chapter = SimpleNamespace(QUESTS=quests, SOFT_DIRECTION=True)
        self.assertEqual(list(chapter_problems("test", chapter)), [])
        a = quests[0]
        self.assertEqual([angle_penalty(a, {"x": x, "y": y})
                          for x, y in [(4, 5), (7, 5), (7, 3)]], [0, 1, 2])
        result = propose("test", chapter)
        self.assertEqual(result, propose("test", chapter))
        quests[2]["x"], quests[2]["y"] = 4, 7
        quests[2]["after"] = ["start"]
        self.assertTrue(any("overlapping rays" in p for p in chapter_problems("test", chapter)))

    def test_real_soft_chapters_preserve_clearance_and_visible_geometry(self):
        for name, module in (("steam", steam), ("mv", mv)):
            with self.subTest(chapter=name):
                self.assertEqual(list(chapter_problems(name, module)), [])
                lines = [line for line in same_chapter_lines(name, module) if line[2]]
                self.assertTrue(roomy(module.QUESTS, lines, None))
                self.assertEqual(list(shared_rays(lines)), [])

    def test_preserves_downward_orientation_and_rejects_hidden_edges(self):
        quests = [
            {"key": "start", "x": 1, "y": 2, "size": 1, "after": [], "hide_lines": False},
            {"key": "finish", "x": 1, "y": 9, "size": 1, "after": ["start"], "hide_lines": False},
        ]
        chapter = SimpleNamespace(QUESTS=quests, DIRECTION="down")
        result = propose("test", chapter)
        self.assertGreater(result["positions"]["finish"][1], result["positions"]["start"][1])
        self.assertLess(result["after"][2], result["before"][2])
        quests[1]["hide_lines"] = True
        with self.assertRaisesRegex(ValueError, "every prerequisite visible"):
            propose("test", chapter)

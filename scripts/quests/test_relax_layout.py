"""Regression cases for the opt-in geometry compactor."""
import copy
import unittest
from types import SimpleNamespace

from chapters import blood
from layout import chapter_problems, same_chapter_lines
from relax_layout import angle_penalty, propose, shared_rays
from relax_chapters import cross_chapter_dependencies
from relax_planarity import full_graph_planarity, planar_drawing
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
        self.assertTrue(report["planar"])

    def test_planarity_reports_crossings_between_visible_edges(self):
        quests = [
            {"key": "a", "x": 0, "y": 0},
            {"key": "b", "x": 2, "y": 2},
            {"key": "c", "x": 0, "y": 2},
            {"key": "d", "x": 2, "y": 0},
        ]
        edges = [(quests[0], quests[1], True), (quests[2], quests[3], True)]
        self.assertFalse(planar_drawing(edges))
        self.assertTrue(planar_drawing([edges[0], (*edges[1][:2], False)]))
        self.assertIsNone(full_graph_planarity(quests, edges))
        self.assertIsNone(full_graph_planarity(quests, [edges[0], (*edges[1][:2], False)]))
        clear = [(quests[0], quests[2], True), (quests[1], quests[3], True)]
        self.assertTrue(full_graph_planarity(quests, clear))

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

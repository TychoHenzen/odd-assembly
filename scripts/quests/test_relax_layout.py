"""Regression cases for the opt-in geometry compactor."""
import copy
import unittest
from types import SimpleNamespace

from chapters import blood, mv, steam
from layout import chapter_problems, same_chapter_lines
from relax_geometry import roomy
from relax_layout import angle_penalty, propose, shared_rays


class RelaxLayoutTests(unittest.TestCase):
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

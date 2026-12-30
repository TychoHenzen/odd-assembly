"""Regression cases for the opt-in geometry compactor."""
import copy
import unittest
from types import SimpleNamespace

from chapters import blood
from layout import chapter_problems, same_chapter_lines
from relax_layout import propose, shared_rays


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

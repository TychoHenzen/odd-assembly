"""Regression coverage for chapter direction and visible-line constraints."""
import unittest
from types import SimpleNamespace

from chapters import mv, steam
from layout import chapter_problems, same_chapter_lines
from relax_geometry import roomy, shared_rays
from relax_layout import propose


class RelaxLayoutDirectionTests(unittest.TestCase):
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

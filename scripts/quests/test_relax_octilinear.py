"""Coordinated exact alignment is deterministic and keeps genuine geometry."""
import copy
import unittest
from types import SimpleNamespace

from relax_geometry import angle_penalty, metrics
from relax_layout import admissible, propose, start
from relax_groups import components, shifts
from relax_octilinear import snap


def chapter():
    quests = []
    for key, x, y, after in (("a", 0, 0, []), ("b", 0, 3, ["a"]),
                            ("c", 3, 5, ["b"]), ("d", 3, 8, ["c"])):
        quests.append({"key": key, "x": x, "y": y, "size": 1, "after": after, "hide_lines": False})
    return SimpleNamespace(QUESTS=quests, SOFT_DIRECTION=True, DIRECTION="right")


class CoordinatedAlignmentTests(unittest.TestCase):
    def test_group_can_translate_without_breaking_vertical_links(self):
        layout = start("test", chapter())
        groups = list(components(layout.module.QUESTS, layout.edges, (1, 0)))
        self.assertIn({"c", "d"}, groups)
        self.assertIn(-1, shifts(layout.edges, {"c", "d"}, (1, 0)))

    def test_actual_geometry_after_snap_is_deterministic_and_bounded(self):
        source = chapter()
        original = copy.deepcopy(source.QUESTS)
        first, second = start("test", source), start("test", source)
        before = metrics(first.module.QUESTS, first.edges)
        self.assertEqual([angle_penalty(a, b) for a, b, _ in first.edges], [0, 2, 0])
        for layout in (first, second):
            snap(layout, admissible)
            self.assertTrue(admissible(layout))
            self.assertTrue(all(angle_penalty(a, b) != 2 for a, b, _ in layout.edges))
            after = metrics(layout.module.QUESTS, layout.edges)
            self.assertTrue(all(a <= b * 1.1 + 1e-9 for a, b in zip(after, before, strict=True)))
        self.assertEqual(first.module.QUESTS, second.module.QUESTS)
        self.assertEqual(source.QUESTS, original)

    def test_actual_proposal_uses_alignment_and_full_measurements(self):
        source = chapter()
        result = propose("test", source)
        self.assertEqual(result, propose("test", source))
        before, after = result["measurements"]["before"], result["measurements"]["after"]
        self.assertEqual(before["edge_angle_counts"]["arbitrary"], 1)
        self.assertEqual(after["edge_angle_counts"]["arbitrary"], 0)
        self.assertEqual(before["component_sizes"], after["component_sizes"])

    def test_strict_direction_unchanged(self):
        source = chapter()
        source.SOFT_DIRECTION = False
        source.DIRECTION = "down"
        layout = start("test", source)
        original = copy.deepcopy(layout.module.QUESTS)
        snap(layout, admissible)
        self.assertEqual(layout.module.QUESTS, original)

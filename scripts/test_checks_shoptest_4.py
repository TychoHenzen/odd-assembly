"""The EV quest graph has no invisible disconnected prerequisites."""
from test_checks_shared import collections, importlib, layout, unittest
from test_checks_support_shoptest import ShopTestFixture


def check_ev_visibility(test, chapter, lines):
    test.assertEqual(len(lines), 28)
    test.assertEqual(sum(shown for _, _, shown in lines), 24)
    test.assertEqual({entry["key"] for entry in chapter.QUESTS if entry["hide_lines"]},
                     {"emitters_and_sensors"})
    # Reading direction is a visual preference; every feasible prerequisite stays visible.
    test.assertEqual({end["key"] for _, end, shown in lines if not shown},
                     {"emitters_and_sensors"})
    test.assertTrue(any(end["key"] == "terrasteel" and shown for _, end, shown in lines))


class ShopTestPart4(ShopTestFixture, unittest.TestCase):
    def test_ev_visible_prerequisite_graph_is_connected(self):
        chapter = importlib.import_module("chapters.ev")
        neighbors = collections.defaultdict(set)
        for start, end, shown in layout.same_chapter_lines("ev", chapter):
            if shown:
                neighbors[start["key"]].add(end["key"])
                neighbors[end["key"]].add(start["key"])
        visited = {chapter.QUESTS[0]["key"]}
        pending = list(visited)
        while pending:
            more = neighbors[pending.pop()] - visited
            visited.update(more)
            pending.extend(more)
        self.assertEqual(visited, {entry["key"] for entry in chapter.QUESTS})

    def test_ev_chapter_layout_has_no_overlapping_icons_or_crossing_lines(self):
        modules, _, _ = self.real_shop()
        chapter = modules["ev"]
        self.assertEqual(list(layout.layout_problems({"ev": chapter})), [])
        lines = layout.same_chapter_lines("ev", chapter)
        check_ev_visibility(self, chapter, lines)
        x = [entry["x"] for entry in chapter.QUESTS]
        self.assertLessEqual(max(x) - min(x), 16)

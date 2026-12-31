"""Proof checks independent of quest drawing coordinates."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "quests"))
from visibility import edge, strict_obstruction  # noqa: E402
from chapters import mv  # noqa: E402
from layout import same_chapter_lines  # noqa: E402
from mv_direction_proof import MV_TWO_HIDE_DIRECTION  # noqa: E402


class QuestVisibilityTest(unittest.TestCase):
    def setUp(self):
        self.paths = ["0 1", "0 2", "0 3", "0 4", "1 2", "2 3", "3 4", "4 1"]
        self.rotation = {
            "0": ["1", "4", "3", "2"],
            "1": ["0", "2", "4"],
            "2": ["1", "0", "3"],
            "3": ["2", "0", "4"],
            "4": ["3", "0", "1"],
        }
        self.edges = {edge(*path.split()) for path in self.paths}
        self.directed = {("1", "0"), ("3", "0"), ("0", "2"), ("0", "4"),
                         ("1", "2"), ("3", "2"), ("3", "4"), ("1", "4")}

    def proof(self):
        return {"paths": self.paths, "rotation": self.rotation, "junction": "0"}

    def test_fixed_planar_rotation_forbids_forward_only_edges(self):
        self.assertTrue(strict_obstruction(self.proof(), self.edges, self.directed))

    def test_proof_cannot_invent_missing_edge_or_reorder_rotation(self):
        self.assertFalse(strict_obstruction(self.proof(), self.edges - {edge("0", "1")},
                                            self.directed))
        self.rotation["0"] = ["1", "3", "4", "2"]
        self.assertFalse(strict_obstruction(self.proof(), self.edges, self.directed))

    def test_actual_mv_two_hide_graph_cannot_be_forward_only(self):
        lines = same_chapter_lines("mv", mv)
        hidden = {"mv_assembler", "mv_chem"}
        directed = {(a["key"], b["key"]) for a, b, _ in lines}
        visible = {edge(a, b) for a, b in directed if b not in hidden}
        self.assertTrue(strict_obstruction(MV_TWO_HIDE_DIRECTION, visible, directed))

    def test_bimodal_rotation_is_not_an_obstruction(self):
        self.directed.remove(("3", "0"))
        self.directed.add(("0", "3"))
        self.assertFalse(strict_obstruction(self.proof(), self.edges, self.directed))


if __name__ == "__main__":
    unittest.main()

"""The EV receipt and new chapter layout retain actual prerequisites and tidy geometry."""
import importlib
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "quests"))
from layout import chapter_problems, same_chapter_lines  # noqa: E402
from relax_report import report_metrics  # noqa: E402


class EvReceiptTest(unittest.TestCase):
    def test_linear_permanent_receipt(self):
        chapter = importlib.import_module("chapters.ev_factory")
        self.assertTrue(chapter.LINEAR)
        receipt = next(quest for quest in chapter.QUESTS if quest["key"] == "titanium_exchange")
        self.assertEqual(receipt["after"], ["ev/void_miner"])
        self.assertEqual(receipt["tasks"], [{"type": "custom"}])
        self.assertFalse(receipt["repeat"])
        self.assertIn("claim", " ".join(receipt["text"]))

    def test_native_receipt_and_focused_fixture_contracts(self):
        for name in ("test_ev_factory_binding.cjs", "test_ev_focused.cjs", "test_ev_factory_provenance.cjs",
                     "test_ev_factory_keys.cjs", "test_ev_factory_order.cjs", "test_ev_factory_site.cjs",
                     "test_ev_factory_manual_hold.cjs"):
            subprocess.run(["node", "--test", str(Path(__file__).with_name(name))], check=True)

    def test_new_ev_chapters_are_compact_visible_and_aligned(self):
        for name, axes, diagonals in (("ae2_ev", 3, 1), ("ev_factory", 1, 0), ("ev_network", 0, 0)):
            with self.subTest(chapter=name):
                chapter = importlib.import_module(f"chapters.{name}")
                self.assertEqual(list(chapter_problems(name, chapter)), [])
                metrics = report_metrics(chapter.QUESTS, same_chapter_lines(name, chapter))
                self.assertTrue(metrics["planar"])
                self.assertEqual(metrics["hidden_line_count"], 0)
                self.assertEqual(metrics["component_sizes"], [len(chapter.QUESTS)])
                self.assertEqual(metrics["edge_angle_counts"],
                                 {"axis_aligned": axes, "diagonal_45_degree": diagonals, "arbitrary": 0})
                self.assertLessEqual(metrics["edge_lengths"]["longest"], 3)
                self.assertLessEqual(metrics["bounds"]["x"] * metrics["bounds"]["y"], 9)

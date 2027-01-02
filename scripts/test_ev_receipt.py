"""The EV gate records a real claimed purchase without depending on resettable shop progress."""
import importlib
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "quests"))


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
        for name in ("test_ev_factory_binding.cjs", "test_ev_focused.cjs"):
            subprocess.run(["node", "--test", str(Path(__file__).with_name(name))], check=True)

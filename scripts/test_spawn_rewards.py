"""Regression fixture from the protected quest rewards before spawn walls."""
import ast
import re
import unittest
from pathlib import Path

import snbt


ROOT = Path(__file__).resolve().parents[1]
# Protected main cd34a760: original quest reward amounts, not the claim table.
EXPECTED = {
    "steam": [1, [["odd:bronze_coin", 9]]],
    "lv": [2, [["odd:steel_coin", 4], ["odd:bronze_coin", 7]]],
    "mv": [3, [["odd:aluminium_coin", 2], ["odd:steel_coin", 5]]],
    "hv": [4, [["odd:aluminium_coin", 2], ["odd:steel_coin", 9]]],
}
QUEST_IDS = {
    "steam": "7EBF0F45DD8AC3F1",
    "lv": "63AAA4E5929974CF",
    "mv": "0B2EED99251D0B43",
    "hv": "4C4CB97483A98CC7",
}


class SpawnRewardParity(unittest.TestCase):
    def test_claim_table_preserves_protected_payments(self):
        source = (ROOT / "kubejs/server_scripts/spawn_boundary.js").read_text(encoding="utf-8")
        table = re.search(r"const SPAWN_BOUNDARY_TIERS = \{\n(.*?)\n\}", source, re.S)
        self.assertIsNotNone(table)
        entries = re.findall(r"^\s+(\w+): (\[.*\]),?$", table.group(1), re.M)
        self.assertEqual({name: ast.literal_eval(value) for name, value in entries}, EXPECTED)
        self.assertEqual([(2 * EXPECTED[tier][0] + 1) ** 2 for tier in EXPECTED], [9, 25, 49, 81])

    def test_claims_keep_team_reward_semantics(self):
        chapters = ROOT / "config/ftbquests/quests/chapters"
        for tier, quest_id in QUEST_IDS.items():
            with self.subTest(tier=tier):
                quests = snbt.parse((chapters / (tier + ".snbt")).read_text(encoding="utf-8"))["quests"]
                quest = next(q for q in quests if q["id"] == quest_id)
                self.assertEqual(len(quest["rewards"]), 1)
                claim = quest["rewards"][0]
                self.assertEqual(claim["type"], "command")
                self.assertTrue(claim["team_reward"])
                self.assertTrue(claim["elevate_perms"])
                self.assertEqual(claim["command"], f"/execute as {{p}} run odd_spawn_claim {tier}")


if __name__ == "__main__":
    unittest.main()

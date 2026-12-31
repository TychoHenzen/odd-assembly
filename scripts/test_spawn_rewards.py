"""Independent reward IDs from protected main and the EV entrance quest."""
import subprocess
import unittest
from pathlib import Path

import snbt


ROOT = Path(__file__).resolve().parents[1]
# Preserve the original four tier rewards and the EV entrance team reward.
EXPECTED = {
    "steam": ("7EBF0F45DD8AC3F1", [("2FCE9471898CDAEC", "odd:bronze_coin", 9)]),
    "lv": ("63AAA4E5929974CF", [("5FDB99BF4AC46050", "odd:steel_coin", 4),
                                ("4B5BF7EF56706E00", "odd:bronze_coin", 7)]),
    "mv": ("0B2EED99251D0B43", [("5B7947C7E2C15AF2", "odd:aluminium_coin", 2),
                                ("1E4FA6C0EE6B14AB", "odd:steel_coin", 5)]),
    "hv": ("4C4CB97483A98CC7", [("143654CE9E56465B", "odd:aluminium_coin", 2),
                                ("5B86DA815DD3A9A5", "odd:steel_coin", 9)]),
    "ev": ("516C151CB81E4F57", [("457E605B6105C211", "odd:aluminium_coin", 5),
                                ("55A609D45B50B100", "odd:steel_coin", 3)]),
}


class SpawnRewardParity(unittest.TestCase):
    def test_native_claim_observer(self):
        subprocess.run(['node', str(ROOT / 'scripts/test-spawn-claims.cjs')], check=True)

    def test_turtle_fixture_respects_spawn_guard(self):
        subprocess.run(['node', str(ROOT / 'scripts/test-turtle-area.cjs')], check=True)

    def test_ev_perimeter_and_guard(self):
        subprocess.run(['node', str(ROOT / 'scripts/test-spawn-walls.mjs')], check=True)

    def test_non_operator_login_proof_survives_log_rotation(self):
        subprocess.run(['pwsh', '-NoProfile', '-File', str(ROOT / 'scripts/test-spawn-login.ps1')], check=True)

    def test_native_rewards_preserve_ids_counts_and_team_flags(self):
        for tier, (quest_id, expected) in EXPECTED.items():
            with self.subTest(tier=tier):
                self.check_rewards(tier, quest_id, expected)

    def check_rewards(self, tier, quest_id, expected):
        rewards = read_rewards(tier, quest_id)
        self.assertEqual([(r["id"], r["item"], r.get("count", 1)) for r in rewards], expected)
        self.assertTrue(all(r["type"] == "item" and r["team_reward"] for r in rewards))


def read_rewards(tier, quest_id):
    chapter = ROOT / "config/ftbquests/quests/chapters" / (tier + ".snbt")
    quests = snbt.parse(chapter.read_text(encoding="utf-8"))["quests"]
    return next(q["rewards"] for q in quests if q["id"] == quest_id)


if __name__ == "__main__":
    unittest.main()

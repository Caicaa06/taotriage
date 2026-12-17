"""Unit tests for TaoTriage scoring. Run: python3 -m unittest -v"""
import unittest

from taotriage import score_subnet, triage

HEALTHY = {
    "id": 64, "name": "ExampleHealthy", "emission_percent": 7.0,
    "emission_miner_burn": 0, "active_miners": 250, "top10_share": 0.35,
    "nakamoto_coefficient": 18, "depth_down_2pct_usd": 150_000,
    "holders_count": 6_000, "price_evolution_d_7": 10,
    "emission_is_enabled": True, "volume_24h_usd": 1_000_000,
    "dereg": {"risk_level": "low"},
}
DEAD = {
    "id": 999, "name": "ExampleDead", "emission_percent": 0,
    "emission_miner_burn": 100, "active_miners": 0, "top10_share": 0.99,
    "nakamoto_coefficient": 1, "depth_down_2pct_usd": 200,
    "holders_count": 12, "price_evolution_d_7": -40,
    "emission_is_enabled": False, "volume_24h_usd": 0,
    "dereg": {"risk_level": "high"},
}


class TestScoring(unittest.TestCase):
    def test_healthy_scores_high_no_flags(self):
        r = score_subnet(HEALTHY)
        self.assertGreaterEqual(r["score"], 80)
        self.assertEqual(r["flags"], [])
        self.assertEqual(r["grade"], "A")

    def test_dead_scores_low_with_flags(self):
        r = score_subnet(DEAD)
        self.assertLessEqual(r["score"], 20)  # capped: emission disabled
        for flag in ("emission_disabled", "no_active_miners", "zero_emission_share"):
            self.assertIn(flag, r["flags"])
        self.assertTrue(any(f.startswith("miner_burn") for f in r["flags"]))
        self.assertTrue(any(f.startswith("dereg_risk") for f in r["flags"]))

    def test_parts_sum_to_score_when_uncapped(self):
        r = score_subnet(HEALTHY)
        self.assertAlmostEqual(sum(r["parts"].values()), r["score"], delta=0.6)

    def test_missing_fields_do_not_crash(self):
        r = score_subnet({"id": 1})
        self.assertGreaterEqual(r["score"], 0)
        self.assertLessEqual(r["score"], 100)

    def test_triage_excludes_root_and_sorts(self):
        rows = triage({"results": [{"id": 0, "name": "Root"}, DEAD, HEALTHY]})
        self.assertEqual([r["netuid"] for r in rows], [64, 999])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Tests for snapshot.py. Run: python3 scripts/token-balancer/test_snapshot.py"""

import json
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import snapshot  # noqa: E402

FIXTURE = {
    "claude": {"provider": "claude", "status": "ok", "planType": "pro", "updatedAt": 1795366851888,
               "session": {"usedPercent": 2, "resetsAt": 1795384799847},
               "weekly": {"usedPercent": 43, "resetsAt": 1795867199847},
               "usageMetadata": {"readingAccount": {"accountId": "secret-id"}}},
    "codex": {"provider": "codex", "status": "ok", "planType": "plus",
              "session": {"usedPercent": 100, "resetDescription": "12:16 PM"},
              "weekly": {"usedPercent": 83}},
    "cursor": {"provider": "cursor", "status": "ok",
               "buckets": [{"name": "Cursor Models", "usedPercent": 70}]},
    "kimi": {"provider": "kimi", "status": "unavailable", "error": "Not signed in to Kimi Code"},
    "opencodeGo": {"provider": "opencodeGo", "status": "error",
                   "error": "No OpenCode Go subscription exists for this account"},
    "minimaxCookieConfigured": False,
    "antigravityAccounts": [{"email": "someone@example.com"}],
}


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        self.rows = {r["provider"]: r for r in snapshot.summarize(FIXTURE)}

    def test_session_overrides_weekly(self):
        self.assertEqual(self.rows["claude"]["headroom"], 98)
        self.assertEqual(self.rows["claude"]["binding_window"], "session")

    def test_over_limit_window_still_holds_other_provider(self):
        entry = {"status": "ok", "session": {"usedPercent": 10}, "monthly": {"usedPercent": 105}}
        row = snapshot.summarize({"other": entry})[0]
        self.assertEqual((row["binding_window"], row["headroom"], row["band"]), ("monthly", 0, "hold"))

    def test_bands(self):
        self.assertEqual(self.rows["claude"]["band"], "ready")
        self.assertEqual(self.rows["cursor"]["band"], "tight")
        self.assertEqual(self.rows["codex"]["band"], "hold")  # a window at 100%
        self.assertEqual(self.rows["kimi"]["band"], "unknown")

    def test_non_provider_keys_are_ignored(self):
        self.assertEqual(set(self.rows), {"claude", "codex", "cursor", "kimi", "opencode-go"})

    def test_no_identity_leaks(self):
        out = json.dumps(snapshot.summarize(FIXTURE))
        self.assertNotIn("secret-id", out)
        self.assertNotIn("@", out)
        self.assertNotIn("No OpenCode Go subscription exists for this account", out)

    def test_order_ready_first(self):
        self.assertEqual(snapshot.summarize(FIXTURE)[0]["provider"], "claude")

    def test_opencode_go_subscription_error_is_separate_from_usage_limit(self):
        row = self.rows["opencode-go"]
        self.assertEqual(row["status"], "error")
        self.assertIsNone(row["headroom"])
        self.assertEqual(row["band"], "unknown")
        self.assertEqual(row["error_class"], "no_go_subscription")
        self.assertNotEqual(row["error_class"], "usage_limit")

    def test_model_catalog_states(self):
        model = "opencode/hy4-flash-free"
        self.assertEqual(snapshot.model_availability(f"{model}\n")[model]["state"], "available")
        self.assertEqual(snapshot.model_availability("opencode/other-model\n")[model]["state"], "unavailable")
        unknown = snapshot.model_availability(None, "timeout")[model]
        self.assertEqual(unknown["state"], "unknown")
        self.assertEqual(unknown["error"], "timeout")
        self.assertEqual(snapshot.model_availability("\n")[model]["state"], "unknown")

    def test_agent_launch_availability_states(self):
        self.assertEqual(snapshot.agent_availability({"opencode"})["opencode"]["state"], "available")
        self.assertEqual(snapshot.agent_availability(set())["opencode"]["state"], "unavailable")
        self.assertEqual(snapshot.agent_availability(set(), "timeout")["opencode"]["state"], "unknown")

    def test_run_usage_limit_is_evidence_not_model_availability(self):
        failure = snapshot.recent_usage_failure([{"sessionId": "secret-id", "title": "private"}])
        self.assertEqual(failure["state"], "observed")
        self.assertEqual(failure["matching_runs"], 1)
        self.assertNotIn("secret-id", json.dumps(failure))
        self.assertNotIn("private", json.dumps(failure))
        self.assertEqual(snapshot.error_class("Free usage limit reached"), "usage_limit")


NOW = 100_000_000
HOUR = 3_600_000


def reading(used, hours=4):
    return dict(status="ok", updatedAt=NOW, session=dict(usedPercent=used, resetsAt=NOW + hours * HOUR),
                weekly=dict(usedPercent=100))


class Balance(unittest.TestCase):
    def setUp(self):
        self.limits = {name: reading(40) for name in snapshot.PAIR}
        self.old = {name: dict(stamp=NOW - HOUR // 2, reset=NOW + 4 * HOUR, used=39)
                    for name in snapshot.PAIR}

    def decide(self):
        return snapshot.balance(self.limits, self.old, 15, NOW)

    def test_both_directions(self):
        for fast, slow in (snapshot.PAIR, snapshot.PAIR[::-1]):
            self.old[fast]["used"] = 30
            decision = self.decide()
            self.assertEqual(decision["next"], slow)
            self.assertEqual(decision["samples"][fast]["state"], "slow")
            self.old[fast]["used"] = 39

    def test_early_no_extrapolation(self):
        self.limits["claude"] = reading(10, 4.99)
        decision = self.decide()
        self.assertEqual(decision["next"], "claude")
        self.assertEqual(decision["metric"], "used")
        self.assertNotIn("projected", decision["samples"]["claude"])

    def test_reset_and_missing(self):
        self.old["claude"]["reset"] -= 5 * HOUR
        self.assertEqual(self.decide()["samples"]["claude"]["state"], "provisional")
        del self.limits["claude"]["session"]
        self.assertEqual(self.decide()["next"], "codex")
        self.limits["codex"]["updatedAt"] -= HOUR
        self.assertEqual(self.decide()["next"], "wait")

    def test_display_matches_decision(self):
        self.old["claude"]["used"] = 30
        del self.limits["codex"]["updatedAt"]
        with patch("snapshot.time.time", return_value=NOW / 1000):
            result = snapshot.snapshot(self.limits, {"stub": True}, self.old)
        self.assertEqual(result["balance"]["next"], "claude")
        self.assertEqual({r["provider"]: r["band"] for r in result["subscriptions"]},
                         {"claude": "slow", "codex": "unknown"})

    def test_tie_and_reserve(self):
        self.assertEqual(self.decide()["next"], "keep split")
        self.assertEqual(snapshot.balance(self.limits, self.old, 60, NOW)["next"], "wait")

    def test_both_under_pressure_keep_working(self):
        for name in snapshot.PAIR:
            self.limits[name] = reading(30)
            self.old[name]["used"] = 20
        self.assertEqual(self.decide()["next"], "keep split")
        self.old["claude"]["used"] = 19
        self.assertEqual(self.decide()["next"], "codex")

    def test_pressure_precedes_provisional_usage(self):
        self.old["claude"]["used"] = 30
        del self.old["codex"]
        self.limits["codex"] = reading(50)
        decision = self.decide()
        self.assertEqual((decision["next"], decision["metric"]), ("codex", "pressure"))

    def test_short_sample_does_not_project(self):
        self.limits["claude"] = reading(1, 4.9)
        self.old["claude"] = dict(stamp=NOW - 180_000, used=0, reset=NOW + 4.9 * HOUR)
        result = self.decide()
        self.assertEqual(result["samples"]["claude"]["state"], "provisional")
        self.assertEqual(result["next"], "claude")

    def test_reset_missing_jitter_expiry_and_near_reset(self):
        self.limits["claude"] = reading(0)
        session = self.limits["claude"]["session"]
        del session["resetsAt"]
        self.assertEqual(self.decide()["next"], "claude")
        session["resetsAt"] = NOW + 5 * HOUR + 1000
        self.assertEqual(self.decide()["next"], "claude")
        session["resetsAt"] = NOW
        self.assertEqual(self.decide()["next"], "codex")
        self.limits["claude"] = reading(60, .05)
        self.assertEqual(self.decide()["next"], "claude")
        self.limits["claude"] = reading(85, .05)
        self.assertEqual(self.decide()["next"], "codex")

    def test_reset_time_changes_choice(self):
        self.limits["codex"] = reading(40, 3)
        self.old["codex"]["reset"] -= HOUR
        self.assertEqual(self.decide()["next"], "codex")


if __name__ == "__main__":
    unittest.main()

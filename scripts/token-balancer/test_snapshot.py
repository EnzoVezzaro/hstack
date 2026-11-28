#!/usr/bin/env python3
"""Tests for snapshot.py. Run: python3 scripts/token-balancer/test_snapshot.py"""

import json
import pathlib
import sys
import unittest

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

    def test_headroom_uses_the_tightest_window(self):
        self.assertEqual(self.rows["claude"]["headroom"], 57)
        self.assertEqual(self.rows["claude"]["binding_window"], "weekly")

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


if __name__ == "__main__":
    unittest.main()

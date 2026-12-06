#!/usr/bin/env python3
"""Run V6 escalation fixtures through the actual stdin/stdout entry point."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).with_name("check.py")


class EscalationTests(unittest.TestCase):
    def run_case(self, reason, change=None, snapshot_change=None):
        proposal = dict(item_id="item-1", expected_version=3, reason=reason,
                        owner="director", evidence_ref="receipt-1",
                        next_action="continue owned work", boundary_key="repo:release:budget",
                        next_check_at="2026-12-07T12:00:00Z")
        proposal.update(change or {})
        snapshot = dict(item_id="item-1", version=3, closed=False,
                        inventory_complete=True, open_escalations=[])
        snapshot.update(snapshot_change or {})
        completed = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=json.dumps(dict(proposal=proposal, snapshot=snapshot)),
            text=True, capture_output=True, check=False,
        )
        self.assertEqual(completed.stderr, "")
        result = json.loads(completed.stdout)
        self.assertEqual(completed.returncode, 1 if result["route"] == "blocked" else 0)
        return result

    def assert_routed(self, result, route, notify=False):
        self.assertEqual(result["route"], route)
        self.assertIs(result["notify_owner"], notify)
        if route != "blocked":
            self.assertTrue(result["continue_unblocked_siblings"])

    def test_operational_choice_and_qa_continue_without_owner(self):
        for reason in ("operational-decision", "verification"):
            with self.subTest(reason=reason):
                result = self.run_case(reason)
                self.assert_routed(result, "in-progress")
                self.assertEqual(result["orca_argv"], ["orca", "bot", "item", "set", "item-1",
                                                        "--expected-version", "3", "--status",
                                                        "in-progress", "--json"])

    def test_dependencies_wait_with_an_explicit_recheck(self):
        for reason in ("dependency", "access"):
            with self.subTest(reason=reason):
                result = self.run_case(reason)
                self.assert_routed(result, "waiting")
                self.assertEqual(result["next_check_at"], "2026-12-07T12:00:00Z")
                self.assertEqual(result["orca_argv"][8:], [
                    "waiting", "--note", "continue owned work (recheck 2026-12-07T12:00:00Z)", "--json"
                ])
                self.assert_routed(self.run_case(reason, {"next_check_at": "tomorrow"}), "blocked")

    def test_missing_authority_is_not_a_grant_or_owner_ping(self):
        self.assert_routed(self.run_case("outside-authority"), "internal-escalation")
        self.assert_routed(self.run_case("invented-reason"), "blocked")

    def test_spend_requires_a_bounded_approval(self):
        self.assert_routed(self.run_case("spend"), "blocked")
        result = self.run_case("spend", self.spend())
        self.assert_routed(result, "needs-you", True)
        self.assertNotIn("orca_argv", result)
        self.assert_routed(self.run_case("spend", {**self.spend(), "max_amount": "NaN"}), "blocked")

    def test_required_recipient_action_is_not_operational_approval(self):
        fields = dict(service="example", manual_step="complete identity check",
                      authorized_alternatives_checked="existing authorized sessions inspected")
        self.assert_routed(self.run_case("required-human-step", fields), "blocked")
        self.assert_routed(self.run_case("required-human-step", {
            **fields, "platform_requires_person": True
        }), "human-handoff", True)

    def test_existing_owner_boundary_is_reused_including_same_item(self):
        for item_id in ("sibling", "item-1"):
            result = self.run_case("spend", self.spend(), {"open_escalations": [
                {"boundary_key": "repo:release:budget", "item_id": item_id}
            ]})
            self.assert_routed(result, "link-existing")
            self.assertEqual(result["existing_items"], [item_id])

    def test_missing_inventory_does_not_allow_owner_notification(self):
        self.assert_routed(self.run_case("spend", self.spend(),
                                        {"inventory_complete": False}), "blocked")

    def test_stale_mismatched_or_closed_items_fail_closed(self):
        for changes in ({"version": 2}, {"item_id": "other"}, {"closed": True}):
            self.assert_routed(self.run_case("operational-decision", snapshot_change=changes),
                               "blocked")

    def test_option_like_identifiers_and_invalid_wait_notes_are_rejected(self):
        self.assert_routed(self.run_case("access", {"item_id": "--help"},
                                        {"item_id": "--help"}), "blocked")
        for next_action in ("line one\nline two", "a" * 201):
            self.assert_routed(self.run_case("access", {"next_action": next_action}), "blocked")

    @staticmethod
    def spend():
        return dict(max_amount="15.00", currency="USD", cost_basis="current one-time quote",
                    beneficiary="service vendor", no_cost_alternative="local build only",
                    question="Approve up to USD 15 for the service?")


if __name__ == "__main__":
    unittest.main(verbosity=2)

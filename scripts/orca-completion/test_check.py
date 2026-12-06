#!/usr/bin/env python3
"""Test the actual finish/recovery command in disposable repositories."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).with_name("check.py")


class CompletionTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        self.evidence = root / "evidence"
        self.evidence.mkdir()
        self.plan_path = root / "plan.json"
        self.checkpoint_path = root / "state.json"
        self.git("init", "-q")
        (self.repo / "fixture").write_text("accepted candidate\n")
        self.git("add", "fixture")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "seed")
        self.sha = self.git("rev-parse", "HEAD")
        self.plan = {"task": "test-1", "owner": "Builder",
                     "deadline": "2099-02-01T15:00:00Z", "max_rounds": 3, "stall_rounds": 2,
                     "criteria": {"acceptance": "External feature check passes",
                                  "handoff": "Independent integrated review passes"}}
        self.plan_path.write_text(json.dumps(self.plan))
        self.digest = subprocess.check_output([sys.executable, str(CLI), "--plan",
                                               str(self.plan_path), "--plan-digest"], text=True).strip()
        self.state = {"task": self.plan["task"], "task_version": 5, "revision": self.sha,
                      "plan_sha256": self.digest, "status": "idle", "rounds": [],
                      "next_action": "Run the external feature check", "evidence": {}}
        for name in self.plan["criteria"]:
            artifact = self.evidence / (name + ".log")
            data = (name + ": pass\n").encode()
            artifact.write_bytes(data)
            self.state["evidence"][name] = {"verifier": "Reviewer", "revision": self.sha,
                                            "plan_sha256": self.digest, "passed": True,
                                            "artifact": artifact.name, "sha256": hashlib.sha256(data).hexdigest()}

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True).strip()

    def check(self, action, code, version=5):
        self.plan_path.write_text(json.dumps(self.plan))
        before = json.dumps(self.state)
        self.checkpoint_path.write_text(before)
        run = subprocess.run([sys.executable, str(CLI), "--plan", str(self.plan_path),
                              "--checkpoint", str(self.checkpoint_path), "--repo", str(self.repo),
                              "--evidence-dir", str(self.evidence), "--task-version", str(version)],
                             capture_output=True, text=True)
        receipt = json.loads(run.stdout)
        self.assertEqual(run.returncode, code, receipt)
        self.assertEqual(receipt["action"], action)
        self.assertFalse(receipt["writes_performed"])
        self.assertEqual(self.checkpoint_path.read_text(), before)
        return receipt

    def test_current_independent_evidence_permits_manual_closeout(self):
        self.assertEqual(self.check("ready_for_manual_closeout", 0)["unverified"], [])

    def test_missing_receipt_runs_one_next_step(self):
        del self.state["evidence"]["handoff"]
        r = self.check("continue_one", 1)
        self.assertEqual(r["unverified"], ["handoff"])
        self.assertEqual(r["round"], 1)

    def test_mutated_artifact_and_self_review_are_not_completion(self):
        (self.evidence / "acceptance.log").write_text("planted mutation\n")
        self.state["evidence"]["handoff"]["verifier"] = " builder "
        self.assertEqual(self.check("continue_one", 1)["unverified"], ["acceptance", "handoff"])

    def test_stale_task_git_and_plan_versions_refuse(self):
        self.assertIn("version", self.check("hold", 2, 6)["reason"])
        self.state["revision"] = "a" * 40
        self.assertIn("Git revision", self.check("hold", 2)["reason"])
        self.state["revision"] = self.sha
        del self.plan["criteria"]["handoff"]
        self.assertIn("plan changed", self.check("hold", 2)["reason"])

    def test_receipt_cannot_be_used_for_a_changed_plan(self):
        self.state["evidence"]["handoff"]["plan_sha256"] = "a" * 64
        self.assertEqual(self.check("continue_one", 1)["unverified"], ["handoff"])

    def test_new_commit_invalidates_old_evidence(self):
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "commit", "--allow-empty", "-qm", "new revision")
        self.state["revision"] = self.git("rev-parse", "HEAD")
        self.assertEqual(self.check("continue_one", 1)["unverified"], ["acceptance", "handoff"])

    def test_dirty_checkout_requires_reverification(self):
        (self.repo / "fixture").write_text("unverified working tree edit\n")
        self.assertEqual(self.check("continue_one", 1)["unverified"], ["acceptance", "handoff"])

    def test_active_paused_or_protected_work_is_not_dispatched(self):
        self.state["status"] = "active"
        self.check("observe", 1)
        self.state["status"] = "cancelled"
        self.check("hold", 2)
        self.state["status"] = "blocked"
        for kind in ("dependency", "access", "owner-approval", "human-only", "policy"):
            with self.subTest(kind=kind):
                self.state["blocker"] = {"kind": kind, "evidence": "recorded", "next_check": "reported trigger"}
                self.assertEqual(self.check("hold", 2)["reason"], kind)

    def test_symlink_outside_evidence_root_is_refused(self):
        outside = self.evidence.parent / "outside.log"
        outside.write_text("acceptance: pass\n")
        link = self.evidence / "acceptance.log"
        link.unlink()
        link.symlink_to(outside)
        self.assertEqual(self.check("continue_one", 1)["unverified"], ["acceptance"])

    def test_repeat_without_progress_stalls_and_improvement_recovers(self):
        self.state["evidence"] = {}
        self.state["rounds"] = [{"number": i, "unverified": 2, "receipt": f"round-{i}"}
                                for i in (1, 2)]
        self.assertIn("no verified progress", self.check("hold", 2)["reason"])
        self.state["rounds"][1]["unverified"] = 1
        self.assertEqual(self.check("continue_one", 1)["round"], 3)

    def test_round_limit_is_not_done(self):
        del self.state["evidence"]["handoff"]
        self.state["rounds"] = [{"number": i, "unverified": 1, "receipt": f"round-{i}"}
                                for i in (1, 2, 3)]
        self.assertIn("budget exhausted", self.check("hold", 2)["reason"])

    def test_time_limit_is_not_done(self):
        self.plan["deadline"] = "2020-01-01T00:00:00Z"
        self.plan_path.write_text(json.dumps(self.plan))
        self.state["plan_sha256"] = subprocess.check_output(
            [sys.executable, str(CLI), "--plan", str(self.plan_path), "--plan-digest"], text=True).strip()
        self.state["evidence"] = {}
        self.assertIn("deadline reached", self.check("hold", 2)["reason"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

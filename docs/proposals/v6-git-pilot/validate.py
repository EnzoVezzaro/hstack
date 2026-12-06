"""Offline acceptance fixtures; never sends requests or changes real worktrees."""
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from writer_lanes import Lane, Plan, Receipt, validate_plan, validate_receipt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


class Policy(unittest.TestCase):
    def test_disabled_ruleset_has_exact_target_and_check(self):
        rule = json.loads((HERE / "ruleset.example.json").read_text())
        self.assertEqual(rule["enforcement"], "disabled")
        self.assertEqual(rule["conditions"]["ref_name"], dict(include=["refs/heads/main"], exclude=[]))
        self.assertEqual(rule["bypass_actors"], [])
        by_type = {r["type"]: r for r in rule["rules"]}
        self.assertEqual(set(by_type), {"deletion", "non_fast_forward", "pull_request", "required_status_checks"})
        checks = by_type["required_status_checks"]["parameters"]
        self.assertEqual(checks["required_status_checks"], [{"context": "skill-contract"}])
        self.assertIs(checks["strict_required_status_checks_policy"], True)

    def test_normal_handoff_records_orca_disposition(self):
        text = (ROOT / "skills/handoff/SKILL.md").read_text()
        closeout = next(line for line in text.splitlines() if "Record dedicated-workspace closeout" in line)
        for phrase in ("only to the explicitly opted-in HSTACK v6 Git pilot", "Orca workspace ID", "Git head", "removed", "ready for authorized removal",
                       "retained", "named owner, next action and review date",
                       "manual content review", "never grants permission to delete"):
            self.assertIn(phrase, closeout)

    def test_pilot_scores_exactly_five_without_fabricating_data(self):
        text = (HERE / "README.md").read_text()
        rows = [line for line in text.splitlines() if line.startswith(tuple(f"| {i} |" for i in range(1, 6)))]
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertEqual(row.count("pending"), 3)


class CombinedGit(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.path = Path(work.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "HSTACK fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        for filename, text in (("title", "original"), ("batch", "10"), ("limit", "10")):
            (self.path / filename).write_text(text + "\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")

    def git(self, *args, check=True):
        return subprocess.run(("git", *args), cwd=self.path, text=True,
                              capture_output=True, check=check, timeout=15)

    def branch(self, name, path, contents):
        self.git("switch", "-qc", name, "main")
        (self.path / path).write_text(contents + "\n")
        self.git("commit", "-qam", name)

    def test_overlapping_conflict_does_not_touch_checkout(self):
        self.branch("left", "title", "left")
        self.branch("right", "title", "right")
        before = self.git("rev-parse", "HEAD").stdout
        check = self.git("merge-tree", "--write-tree", "--name-only", "left", "right", check=False)
        self.assertEqual(check.returncode, 1)
        self.assertIn("title", check.stdout.splitlines())
        self.assertEqual(self.git("rev-parse", "HEAD").stdout, before)
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    def test_clean_merge_can_fail_combined_behavior(self):
        self.branch("batch-increase", "batch", "12")
        self.branch("limit-decrease", "limit", "8")
        tree = self.git("merge-tree", "--write-tree", "batch-increase", "limit-decrease").stdout.strip()
        batch = int(self.git("show", f"{tree}:batch").stdout)
        limit = int(self.git("show", f"{tree}:limit").stdout)
        self.assertGreater(batch, limit)
        self.assertEqual(self.git("status", "--porcelain").stdout, "")


class WriterLanes(unittest.TestCase):
    def setUp(self):
        self.docs = Lane("docs-writer", "docs-workspace", "docs-session", ("docs/**",), ("docs-format",))
        self.tests = Lane("tests-writer", "tests-workspace", "tests-session", ("tests/**",), ("fixture-format",))
        self.plan = Plan("hstack", 19, "integration", "pr-owner",
                         "a" * 40, "b" * 40, "lease-1", (self.docs, self.tests))
        self.contracts = {"docs-format": None, "fixture-format": None, "lockfile": "tests-writer"}
        self.integrated_sha = "c" * 40
        self.receipt = Receipt(self.plan, self.integrated_sha, "reviewer", read_only=True, passed=True)

    def check_lanes(self, *lanes):
        validate_plan(replace(self.plan, lanes=lanes), self.contracts)

    def test_disjoint_lanes_and_current_receipt(self):
        self.check_lanes(self.docs)
        self.check_lanes(self.docs, self.tests)
        validate_receipt(self.plan, self.integrated_sha, self.receipt)

    def test_nested_and_exact_file_claims_block_fanout(self):
        for globs in (("docs/guides/**",), ("Docs/guides/new.md",), ("docs/**",), ("docs",)):
            with self.subTest(globs=globs), self.assertRaisesRegex(ValueError, "overlapping file"):
                self.check_lanes(replace(self.tests, globs=globs), self.docs)
        with self.assertRaisesRegex(ValueError, "overlapping file"):
            self.check_lanes(replace(self.docs, globs=("README.md",)),
                             replace(self.tests, globs=("README.md",)))
        self.check_lanes(self.docs, replace(self.tests, globs=("docs-old/**",)))

    def test_shared_contract_blocks_fanout_across_disjoint_files(self):
        with self.assertRaisesRegex(ValueError, "overlapping semantic contract"):
            self.check_lanes(self.docs, replace(self.tests, contracts=self.docs.contracts))

    def test_unknown_claims_fail_closed(self):
        for changes, reason in (
            ({"globs": ()}, "require file and semantic"),
            ({"contracts": ()}, "require file and semantic"),
            ({"contracts": ("unregistered",)}, "unknown semantic contract"),
            ({"globs": ("tests/*.py",)}, "unsupported file claim"),
            ({"globs": ("tests/../docs/**",)}, "unsupported file claim"),
            ({"globs": ("/tests/**",)}, "unsupported file claim"),
        ):
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, reason):
                self.check_lanes(self.docs, replace(self.tests, **changes))

    def test_shared_edit_requires_its_owner_in_serial(self):
        shared = replace(self.tests, globs=("package-lock.json",), contracts=("lockfile",))
        self.check_lanes(shared)
        for lanes in ((self.docs, shared), (replace(shared, owner=self.docs.owner),)):
            with self.subTest(lanes=lanes), self.assertRaisesRegex(ValueError, "serial lane"):
                self.check_lanes(*lanes)

    def test_lane_limit_and_unique_owners_workspaces_and_sessions(self):
        with self.assertRaisesRegex(ValueError, "one or two writer lanes"):
            self.check_lanes(self.docs, self.tests, self.docs)
        for changes in ({"owner": self.docs.owner}, {"workspace": self.docs.workspace},
                        {"session": self.docs.session},
                        {"workspace": self.plan.workspace}):
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "duplicate"):
                self.check_lanes(self.docs, replace(self.tests, **changes))
        for changes in ({"owner": "unknown"}, {"workspace": ""}, {"session": "pending"}):
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "missing lane"):
                self.check_lanes(self.docs, replace(self.tests, **changes))

    def test_plan_requires_exact_base_and_head(self):
        for changes in ({"base": "main"}, {"head": "abcdef1"}):
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "full base/head"):
                validate_plan(replace(self.plan, **changes), self.contracts)

    def test_stale_receipts_rejected_on_restart_or_revision_change(self):
        for changes in ({"base": "d" * 40}, {"head": "d" * 40}, {"lease": "lease-2"},
                        {"lanes": (self.docs, replace(self.tests, session="new-session"))},
                        {"workspace": "new-integration"}):
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "stale"):
                validate_receipt(replace(self.plan, **changes), self.integrated_sha, self.receipt)
        with self.assertRaisesRegex(ValueError, "stale"):
            validate_receipt(self.plan, "d" * 40, self.receipt)

    def test_receipt_requires_independent_passing_read_only_verification(self):
        for owner in (self.plan.owner, self.docs.owner, self.tests.owner.upper(), "unknown"):
            with self.subTest(owner=owner), self.assertRaisesRegex(ValueError, "independent"):
                validate_receipt(self.plan, self.integrated_sha, replace(self.receipt, verifier=owner))
        for changes in ({"read_only": False}, {"passed": False}):
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "passing read-only"):
                validate_receipt(self.plan, self.integrated_sha, replace(self.receipt, **changes))


if __name__ == "__main__":
    unittest.main(verbosity=2)

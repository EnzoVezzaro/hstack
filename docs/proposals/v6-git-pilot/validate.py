"""Offline acceptance fixtures; never sends requests or changes real worktrees."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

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
        for phrase in ("Orca workspace ID", "Git head", "removed", "ready for authorized removal",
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


if __name__ == "__main__":
    unittest.main(verbosity=2)

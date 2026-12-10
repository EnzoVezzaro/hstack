import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import unittest
from unittest.mock import patch
from check import check, workspace_blockers


class CloseoutTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.primary = self.root / "primary"
        self.worktree = self.root / "worktree"
        self.remote = self.root / "remote.git"
        self.git(self.root, "init", "--bare", self.remote)
        self.git(self.root, "init", "-b", "main", self.primary)
        self.git(self.primary, "config", "user.name", "Fixture")
        self.git(self.primary, "config", "user.email", "fixture@example.invalid")
        (self.primary / ".gitignore").write_text("artifact\n")
        self.git(self.primary, "add", ".gitignore")
        self.git(self.primary, "commit", "-m", "base")
        self.git(self.primary, "remote", "add", "origin", self.remote)
        self.git(self.primary, "push", "origin", "main")
        self.git(self.primary, "worktree", "add", "-b", "finished", self.worktree)
        self.row = dict(path=str(self.worktree), workspaceKind="git", isMainWorktree=False,
                        defaultBranch=False, status="inactive", workspaceStatus="done", terminalVerdict="none",
                        liveTerminalCount=0, unverifiableTerminalCount=0, agents=[])

    @staticmethod
    def git(path, *args):
        return subprocess.check_output(["git", "-C", path, *args], stderr=subprocess.PIPE, text=True)

    def probe(self):
        from check import run
        def dispatch(*args):
            if args[0] == "orca":
                return json.dumps(dict(ok=True, result=dict(truncated=False, worktrees=[self.row])))
            return run(*args)
        with patch("check.run", side_effect=dispatch):
            return check(self.worktree, "origin", "main")

    def test_clean_merged_is_read_only_ready(self):
        self.assertEqual(self.probe(), [])
        self.assertTrue(self.worktree.exists())

    def test_dirty_and_ignored_files_are_preserved(self):
        (self.worktree / "note").write_text("draft")
        (self.worktree / "artifact").write_text("render")
        self.assertIn("tracked or untracked work remains", self.probe())
        self.assertIn("ignored files require review and preservation", self.probe())
        self.assertEqual((self.worktree / "artifact").read_text(), "render")

    def test_unique_commit_blocks_closeout(self):
        self.git(self.worktree, "commit", "--allow-empty", "-m", "unfinished")
        self.assertIn("workspace HEAD is not an ancestor of the remote base", self.probe())

    def test_remote_change_without_fetch_blocks_closeout(self):
        cached = self.git(self.primary, "rev-parse", "refs/remotes/origin/main").strip()
        self.git(self.primary, "commit", "--allow-empty", "-m", "new upstream")
        self.git(self.primary, "push", "origin", "main")
        # Force a stale tracking-ref fixture independently of Git push behavior.
        self.git(self.primary, "update-ref", "refs/remotes/origin/main", cached)
        self.assertIn("cached base does not match live remote; fetch and recheck", self.probe())

    def test_active_and_unfinished_workspace_block(self):
        self.row.update(liveTerminalCount=1, workspaceStatus="in-progress")
        self.assertIn("active or unverified terminal", self.probe())
        self.assertIn("Orca task not marked complete; retain with a next action", self.probe())

    def test_incomplete_inventory_blocks_closeout(self):
        self.assertEqual(workspace_blockers({"truncated": True}, self.worktree), ["incomplete Orca inventory"])

    def test_locked_workspace_blocks_closeout(self):
        self.git(self.primary, "worktree", "lock", self.worktree)
        self.assertEqual(self.probe(), ["unlisted or locked Git worktree"])


if __name__ == "__main__":
    unittest.main()

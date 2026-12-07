"""End-to-end installer tests with isolated Git and fake GitHub; never open Orca."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import unittest

INSTALLER = Path(__file__).with_name("install-ceo-v6.sh")


class CEOInstall(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "release-source"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "HSTACK Tests")
        self.git("config", "user.email", "test@example.invalid")
        self.fixture_installer = self.repo / "scripts/install/install-ceo-v6.sh"
        self.fixture_installer.parent.mkdir(parents=True)
        shutil.copy2(INSTALLER, self.fixture_installer)
        for name in (
            "skills/hstack-v6/SKILL.md",
            "skills/hstack-v6/references/hstack-v6.md",
            "skills/hstack-v6/references/skill-contract.md",
            "skills/hstack-v6/references/model-routing.md",
            "scripts/orca-escalation/check.py",
            "scripts/orca-completion/check.py",
            "scripts/orca-parallel/plan.py",
        ):
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"fixture for {name}\n")
        self.first = self.commit("release one")
        self.home = self.root / "ceo-agent"
        self.skills = self.home / "skills"
        self.skills.mkdir(parents=True)
        self.legacy = self.skills / "hstack-v6-escalation-preflight"
        self.legacy.mkdir()
        (self.legacy / "SKILL.md").write_text("keep exact old scope\n")
        self.unrelated = self.skills / "existing-user-skill"
        self.unrelated.mkdir()
        (self.unrelated / "SKILL.md").write_text("unrelated\n")
        (self.home / "AGENTS.md").write_text("bot identity and rules\n")
        self.active = self.skills / "hstack-v6"
        self.store = self.home / ".hstack-v6"
        fake_bin = self.root / "fake-bin"
        fake_bin.mkdir()
        fake = fake_bin / "gh"
        fake.write_text(
            """#!/usr/bin/env python3
import json, os, sys
assert sys.argv[1:4] == ["api", "--hostname", "github.com"]
prefix = "repos/EnzoVezzaro/hstack/"
resource = sys.argv[4]
assert resource.startswith(prefix)
kind, tag = resource.rsplit("/", 1)
if kind.endswith("releases/tags"):
    print(json.dumps({
        "tag_name": tag,
        "html_url": "https://github.com/EnzoVezzaro/hstack/releases/tag/" + tag,
        "published_at": "2026-12-07T13:00:00Z",
        "draft": os.environ.get("MOCK_DRAFT") == "1",
        "prerelease": os.environ.get("MOCK_PRERELEASE") == "1",
    }))
else:
    assert kind.endswith("/commits")
    print(json.dumps({"sha": os.environ["MOCK_PUBLISHED_SHA"]}))
"""
        )
        fake.chmod(0o700)
        self.env = dict(os.environ, PATH=f"{fake_bin}{os.pathsep}{os.environ['PATH']}",
                        MOCK_PUBLISHED_SHA=self.first)

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True).strip()

    def commit(self, title):
        self.git("add", ".")
        self.git("commit", "-qm", title)
        return self.git("rev-parse", "HEAD")

    def invoke(self, action, revision=None, tag=None, *, ok=True, **env):
        cmd = [str(self.fixture_installer), action, "--ceo-home", str(self.home)]
        if revision:
            cmd.extend(["--revision", revision])
        if tag:
            cmd.extend(["--tag", tag])
        out = subprocess.run(cmd, text=True, capture_output=True, env=self.env | env)
        self.assertEqual(out.returncode == 0, ok, out.stderr)
        return json.loads(out.stdout) if ok else out.stderr

    def stage(self, revision=None):
        return self.invoke("stage", revision or self.first)

    def activate(self, revision=None, tag="v6.0.1", **kwargs):
        return self.invoke("activate", revision or self.first, tag, **kwargs)

    def test_stage_is_inert_and_preserves_scope(self):
        self.assertFalse(self.invoke("status")["active"])
        self.assertFalse(self.store.exists())
        first = self.stage()
        self.assertEqual(first, self.stage())
        self.assertTrue(self.legacy.exists())
        self.assertFalse(self.active.exists())
        self.assertEqual(first["staged_revision"], self.first)
        self.assertEqual(first["files"], 7)

    def test_activate_verified_release_then_restore_original(self):
        self.stage()
        first = self.activate()
        self.assertTrue(first["changed"])
        self.assertEqual(self.invoke("status")["revision"], self.first)
        self.assertTrue(self.active.is_dir())
        self.assertFalse(self.active.is_symlink())
        self.assertFalse(self.legacy.exists())
        self.assertEqual(
            (self.store / "legacy" / self.legacy.name / "SKILL.md").read_text(),
            "keep exact old scope\n",
        )
        self.assertFalse(self.activate()["changed"])
        self.assertEqual(self.invoke("rollback")["rolled_back"], self.first)
        self.assertFalse(self.invoke("status")["active"])
        self.assertEqual((self.legacy / "SKILL.md").read_text(), "keep exact old scope\n")
        self.assertEqual((self.unrelated / "SKILL.md").read_text(), "unrelated\n")
        self.assertEqual((self.home / "AGENTS.md").read_text(), "bot identity and rules\n")
        self.assertTrue((self.store / "releases" / self.first).is_dir())

    def test_unreleased_or_foreign_sha_fail_closed(self):
        self.stage()
        for overrides in (
            {"MOCK_DRAFT": "1"}, {"MOCK_PRERELEASE": "1"},
            {"MOCK_PUBLISHED_SHA": "b" * 40},
        ):
            self.assertIn("not published", self.activate(ok=False, **overrides))
        self.assertIn("stable v6 tag", self.activate(tag="v6.0.1-rc.1", ok=False))
        self.assertTrue(self.legacy.exists())
        self.assertFalse(self.active.exists())

    def test_dirty_or_unpinned_source_does_not_stage(self):
        self.assertIn("clean checkout", self.invoke("stage", "1" * 40, ok=False))
        (self.repo / "untracked").write_text("local")
        self.assertIn("clean checkout", self.invoke("stage", self.first, ok=False))
        self.assertFalse(self.active.exists())

    def test_staged_payload_tampering_blocks_activate(self):
        self.stage()
        staged = self.store / "releases" / self.first / "skill/SKILL.md"
        staged.write_text("forged")
        self.assertIn("checksums", self.activate(ok=False))
        self.assertTrue(self.legacy.exists())
        self.assertFalse(self.active.exists())

    def test_externally_edited_active_skill_refuses_rollback(self):
        self.stage()
        self.activate()
        (self.active / "SKILL.md").write_text("user edit")
        self.assertIn("checksums", self.invoke("rollback", ok=False))
        self.assertEqual((self.active / "SKILL.md").read_text(), "user edit")
        self.assertFalse(self.legacy.exists())

    def test_unmanaged_destination_not_overwritten(self):
        self.active.mkdir()
        (self.active / "SKILL.md").write_text("hand-installed")
        self.assertIn("unmanaged", self.invoke("stage", self.first, ok=False))
        self.assertEqual((self.active / "SKILL.md").read_text(), "hand-installed")

    def test_tracked_symlinks_are_rejected(self):
        (self.repo / "skills/hstack-v6/redirection").symlink_to("/etc/passwd")
        revision = self.commit("unsafe synthetic release")
        self.assertIn("unsupported entry", self.invoke("stage", revision, ok=False))
        self.assertFalse(self.active.exists())

    def test_new_release_can_roll_back_to_prior_verified_v6(self):
        self.stage()
        self.activate()
        (self.repo / "skills/hstack-v6/SKILL.md").write_text("verified second")
        second = self.commit("second v6 release")
        self.stage(second)
        self.activate(second, tag="v6.0.2", MOCK_PUBLISHED_SHA=second)
        self.assertEqual(self.invoke("status")["revision"], second)
        self.assertEqual(self.invoke("rollback")["active_revision"], self.first)
        self.assertEqual(self.invoke("status")["revision"], self.first)
        self.assertFalse(self.legacy.exists())

    def test_refuses_symlinked_skills_root(self):
        self.skills.rename(self.home / "elsewhere")
        self.skills.symlink_to(self.home / "elsewhere", target_is_directory=True)
        self.assertIn("real directory", self.invoke("stage", self.first, ok=False))
        self.assertFalse(self.store.exists())


if __name__ == "__main__":
    unittest.main()

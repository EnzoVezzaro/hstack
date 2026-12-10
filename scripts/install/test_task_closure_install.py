"""Profile overlay installation tests; isolated from real bot homes."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

INSTALL = Path(__file__).with_name("install-task-closure.py")


class TaskClosureInstall(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.home = self.root / "director"
        self.home.mkdir()
        self.profile = self.home / "SOUL.md"
        self.profile.write_bytes(b"# Director\n\nExisting rules\n")
        self.profile.chmod(0o640)

    def call(self, *args):
        return subprocess.run([sys.executable, "-B", str(INSTALL), "--bots-root",
                               str(self.root), "--bot", "director", *args],
                              text=True, capture_output=True)

    def test_install_and_idempotent_check(self):
        baseline = self.profile.read_bytes()
        self.assertEqual(self.call("--check").returncode, 1)
        self.assertEqual(self.profile.read_bytes(), baseline)
        self.assertEqual(self.call().returncode, 0)
        installed = self.profile.read_bytes()
        self.assertTrue(installed.startswith(baseline))
        self.assertEqual(installed.count(b"hstack-v6-task-closure:start"), 1)
        self.assertEqual(self.profile.stat().st_mode & 0o777, 0o640)
        self.assertEqual(self.call("--check").returncode, 0)
        self.assertEqual(self.call("--bot", "director").returncode, 0)
        self.assertEqual(self.profile.read_bytes(), installed)

    def test_rejects_symlink_before_changing_any_profiles(self):
        baseline = self.profile.read_bytes()
        (self.root / "unsafe").symlink_to(self.home, target_is_directory=True)
        self.assertEqual(self.call("--bot", "unsafe").returncode, 2)
        self.assertEqual(self.profile.read_bytes(), baseline)

    def test_rejects_malformed_managed_block(self):
        broken = b"# Director\n<!-- hstack-v6-task-closure:start -->\n"
        self.profile.write_bytes(broken)
        self.assertEqual(self.call().returncode, 2)
        self.assertEqual(self.profile.read_bytes(), broken)


if __name__ == "__main__":
    unittest.main()

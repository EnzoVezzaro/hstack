"""Offline design pack routing/evidence fixtures, not a v6 runtime adapter."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent


def stages(mode):
    if mode not in ("greenfield", "redesign", "audit"):
        raise ValueError("unsupported design mode")
    return ("reference", "review") if mode == "audit" else ("reference", "build", "review")


def outcome(browser, key_flow, required_viewports, blockers):
    if not browser or not required_viewports:
        return "partial"
    return "blocked" if blockers or not key_flow else "verified"


class DesignPack(unittest.TestCase):
    def test_four_skill_contracts_and_links(self):
        expected = {"design", "design-reference", "design-build", "design-review"}
        self.assertEqual({p.parent.name for p in ROOT.glob("skills/*/SKILL.md")}, expected)
        for name in expected:
            path = ROOT / "skills" / name / "SKILL.md"
            body = path.read_text()
            self.assertTrue(body.startswith("---\nname: " + name + "\ndescription:"))
            for location in re.findall(r"\]\(([^)]+\.md)\)", body):
                if not location.startswith("https:"):
                    self.assertTrue((path.parent / location).is_file(), location)

    def test_greenfield_and_redesign_have_build_and_review(self):
        for mode in ("greenfield", "redesign"):
            self.assertEqual(stages(mode), ("reference", "build", "review"))

    def test_audit_omits_build_and_unknown_mode_fails(self):
        self.assertEqual(stages("audit"), ("reference", "review"))
        with self.assertRaises(ValueError):
            stages("publish")

    def test_no_browser_or_missing_viewport_is_partial(self):
        self.assertEqual(outcome(False, True, True, False), "partial")
        self.assertEqual(outcome(True, True, False, False), "partial")

    def test_visual_pass_cannot_override_broken_main_interaction(self):
        self.assertEqual(outcome(True, False, True, False), "blocked")
        self.assertEqual(outcome(True, True, True, True), "blocked")
        self.assertEqual(outcome(True, True, True, False), "verified")

    def test_five_sources_are_listed_once_in_pilot_index(self):
        index = (ROOT / "README.md").read_text()
        repos = ("DavidHDev/react-bits", "cth9191/site-clone", "juliobsz/skills",
                 "Nutlope/hallmark", "VoltAgent/awesome-design-md")
        for repo in repos:
            self.assertEqual(index.count("https://github.com/" + repo), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

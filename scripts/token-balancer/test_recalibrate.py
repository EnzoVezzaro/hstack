#!/usr/bin/env python3
"""Tests for recalibrate.py. Run: python3 scripts/token-balancer/test_recalibrate.py"""

import contextlib
import io
import json
import pathlib
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import recalibrate  # noqa: E402
import snapshot  # noqa: E402

NOW = 1_800_000_000_000
HOUR = recalibrate.HOUR


def entry(used, hours=3, account="account-1", weekly=100):
    return dict(status="ok", updatedAt=NOW, session=dict(usedPercent=used, resetsAt=NOW + hours * HOUR),
                weekly=dict(usedPercent=weekly), extraUsage=dict(remaining=999),
                usageMetadata=dict(readingAccount=dict(accountId=account)))


def earlier(name, limits, used, minutes=30):
    return dict(provider=name, account=recalibrate.account_key(limits[name]), used=used,
                stamp=NOW - minutes * 60_000, reset=limits[name]["session"]["resetsAt"])


def run(claude, codex, before=None, prefer=None, reserve=15):
    """claude/codex are entries; before maps a side to its used % 30 minutes ago."""
    limits = {"claude": claude, "codex": codex}
    history = [earlier(name, limits, used) for name, used in (before or {}).items()]
    decision = snapshot.balance(limits, recalibrate.baselines(limits, history), reserve, NOW)
    return recalibrate.plan(decision, prefer, NOW)


class Outlook(unittest.TestCase):
    def test_recent_pace_and_run_out(self):
        side = run(entry(40), entry(20), {"claude": 25, "codex": 20})["sides"]["claude"]
        self.assertEqual((side["left"], side["pace"], side["basis"]), (60, 30, "recent"))
        self.assertEqual(side["runs_out"], NOW + 2 * HOUR)
        self.assertEqual(side["resets"], NOW + 3 * HOUR)
        self.assertTrue(side["runs_out_before_reset"])

    def test_first_run_uses_labelled_window_average(self):
        result = run(entry(60), entry(20))
        side = result["sides"]["claude"]
        self.assertEqual((side["pace"], side["basis"]), (30, "window average"))
        self.assertTrue(any("window average" in w for w in result["warnings"]))
        self.assertEqual(result["pause"], [])

    def test_early_average_is_not_used(self):
        side = run(entry(10, 4.5), entry(20))["sides"]["claude"]
        self.assertEqual((side["pace"], side["runs_out"]), (None, None))

    def test_idle_side_never_runs_out(self):
        side = run(entry(40), entry(20), {"claude": 40})["sides"]["claude"]
        self.assertEqual((side["pace"], side["runs_out"]), (0, None))


class Plan(unittest.TestCase):
    def test_both_directions_without_priority(self):
        for fast, calm in (snapshot.PAIR, snapshot.PAIR[::-1]):
            result = run(entry(40), entry(40), {fast: 25, calm: 39})
            self.assertEqual((result["new_work"], result["fallback"]), (calm, fast))
            self.assertEqual(result["pause"], [dict(side=fast, move_to=calm)])
            self.assertEqual(result["reviews"], "opposite side from the author")

    def test_priority_takes_work_and_reviews_and_still_warns(self):
        for side, other in (snapshot.PAIR, snapshot.PAIR[::-1]):
            result = run(entry(40), entry(40), {side: 25, other: 39}, prefer=side)
            self.assertEqual((result["new_work"], result["reviews"], result["fallback"]), (side, side, other))
            self.assertTrue(any(w.startswith(f"{side}: at this pace it runs out") for w in result["warnings"]))

            # The side being sent new work must not also be told to move work away.
            self.assertEqual(result["pause"], [])

    def test_priority_still_relieves_the_other_side(self):
        result = run(entry(40), entry(40), {"claude": 39, "codex": 25}, prefer="claude")
        self.assertEqual((result["new_work"], result["pause"]), ("claude", [dict(side="codex", move_to="claude")]))

    def test_single_open_side_without_priority_needs_a_different_model(self):
        for out, only in (snapshot.PAIR, snapshot.PAIR[::-1]):
            stale = entry(5)
            stale["updatedAt"] -= HOUR
            for unavailable in (entry(100), stale):
                sides = {out: unavailable, only: entry(20)}
                result = run(sides["claude"], sides["codex"])
                self.assertEqual((result["new_work"], result["reviews"]), (only, only))
                rule = f"{only}-authored work needs a different included model there, or waits for {out}"
                self.assertEqual(result["review_rule"], rule)
                self.assertIn(rule, recalibrate.report(result))

    def test_review_rule_absent_when_opposite_side_or_priority_applies(self):
        self.assertIsNone(run(entry(20), entry(20))["review_rule"])
        self.assertIsNone(run(entry(20), entry(100), prefer="claude")["review_rule"])

    def test_priority_falls_back_at_reserve_but_reviews_may_use_it(self):
        result = run(entry(90), entry(20), prefer="claude")
        self.assertEqual((result["new_work"], result["reviews"], result["fallback"]), ("codex", "claude", None))
        self.assertEqual(result["pause"], [dict(side="claude", move_to="codex")])
        self.assertTrue(any("Priority claude cannot" in w for w in result["warnings"]))

    def test_exhausted_priority_uses_other_side_for_everything(self):
        result = run(entry(100), entry(20), prefer="claude")
        self.assertEqual((result["new_work"], result["reviews"]), ("codex", "codex"))
        self.assertTrue(any("do not use paid credits" in w for w in result["warnings"]))

    def test_both_exhausted_waits(self):
        for prefer in (None, "claude", "codex"):
            result = run(entry(100), entry(100), prefer=prefer)
            self.assertEqual((result["new_work"], result["reviews"], result["fallback"]), ("wait", "wait", None))
            self.assertTrue(all(p["move_to"] is None for p in result["pause"]))

    def test_unknown_side_gets_nothing(self):
        stale = entry(5)
        stale["updatedAt"] -= HOUR
        result = run(stale, entry(50), prefer="claude")
        self.assertEqual((result["new_work"], result["reviews"]), ("codex", "codex"))
        self.assertEqual(result["pause"], [])

    def test_both_too_fast_relieves_only_one(self):
        result = run(entry(40), entry(50), {"claude": 25, "codex": 30})
        self.assertEqual(result["new_work"], "claude")
        self.assertEqual(result["pause"], [dict(side="codex", move_to=None)])

    def test_only_usable_side_keeps_working(self):
        result = run(entry(90), entry(50), {"codex": 30})
        self.assertEqual(result["new_work"], "codex")
        self.assertEqual(result["pause"], [dict(side="claude", move_to=None)])

    def test_slow_side_about_to_reset_is_not_paused(self):
        result = run(entry(82, 0.1), entry(20), {"claude": 60, "codex": 19})
        self.assertEqual(result["sides"]["claude"]["state"], "slow")
        self.assertEqual(result["pause"], [])

    def test_weekly_use_never_changes_the_plan(self):
        for prefer in (None, "claude"):
            self.assertEqual(run(entry(30, weekly=0), entry(50, weekly=0), prefer=prefer),
                             run(entry(30, weekly=100), entry(50, weekly=0), prefer=prefer))


class History(unittest.TestCase):
    def test_account_switch_and_age_discard_history(self):
        limits = {"claude": entry(40), "codex": entry(40)}
        good = earlier("claude", limits, 30)
        self.assertEqual(recalibrate.baselines(limits, [good])["claude"], good)
        self.assertEqual(recalibrate.baselines(limits, [dict(good, account="other")]), {})
        for minutes in (5, 90):
            self.assertEqual(recalibrate.baselines(limits, [earlier("claude", limits, 30, minutes)]), {})

    def test_latest_eligible_reading_wins(self):
        limits = {"claude": entry(40), "codex": entry(40)}
        readings = [earlier("claude", limits, 20, 50), earlier("claude", limits, 30, 20), earlier("claude", limits, 39, 5)]
        self.assertEqual(recalibrate.baselines(limits, readings)["claude"]["used"], 30)

    def test_bad_history_file_is_ignored(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "readings.json"
            self.assertEqual(recalibrate.read_history(path), [])
            for text in ("{broken", "{}", '[1, {"provider": "claude"}]'):
                path.write_text(text)
                self.assertEqual(recalibrate.read_history(path), [])


class CommandLine(unittest.TestCase):
    def call(self, limits, *argv, now=NOW):
        out = io.StringIO()
        with patch("recalibrate.time.time", return_value=now / 1000), \
                patch("snapshot.load", return_value=limits), contextlib.redirect_stdout(out):
            recalibrate.main(list(argv))
        return out.getvalue()

    def test_two_runs_measure_pace_and_leak_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "private" / "readings.json"
            first = {"claude": entry(30, account="secret-account"), "codex": entry(20, account="secret-account")}
            output = self.call(first, "--state", str(path))
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            second = json.loads(json.dumps(first))
            for item in second.values():
                item["updatedAt"] = NOW + HOUR // 2
            second["claude"]["session"]["usedPercent"] = 50
            output += self.call(second, "claude", "--state", str(path), now=NOW + HOUR // 2)
            self.assertIn("40 points/h (recent)", output)
            self.assertIn("BEFORE reset", output)
            self.assertIn("New work: claude (priority claude), fallback: codex", output)
            self.assertIn("separate instance, never the author", output)
            self.assertNotIn("secret-account", output + path.read_text())
            self.assertEqual(len(json.loads(path.read_text())), 4)

    def test_saved_input_does_not_write_history(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "readings.json"
            self.call({"claude": entry(30), "codex": entry(20)}, "--input", "saved.json", "--state", str(path), "--json")
            self.assertFalse(path.exists())

    def test_unknown_priority_is_rejected(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            recalibrate.main(["gemini"])


if __name__ == "__main__":
    unittest.main()

import copy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from plan import plan


NOW = datetime(2026, 12, 7, 13, tzinfo=timezone.utc)
SHA = "a" * 40


def fixture(n=5):
    ids = {"coordinator": "bot:CEO", "runtime": "local", "run": "run:existing"}
    lanes, tasks, worktrees = [], [], []
    for i in range(n):
        lane = {
            "task": f"t{i}",
            "owner": f"bot:owner-{i}",
            "repo": "example/portfolio",
            "worktree": f"workspace-{i}",
            "expected_version": 2,
            "revision": SHA,
            "assignment": "Check that the existing help page links correctly.",
            "acceptance": "Independent review demonstrates the linked page loads.",
            "intent": "docs",
            "mode": "write",
            "paths": [f"docs/work-{i}/**"],
            "contracts": [f"doc-{i}"],
            "authorization": {
                "explicit": True, "no_spend": True, "no_external_effects": True,
                "receipt": f"item-approved-{i}",
            },
            "model": {
                "provider": "example-local", "id": "exact-model",
                "verified_free": True, "entitlement_receipt": "current-entitlement",
            },
        }
        lanes.append(lane)
        tasks.append({
            "id": lane["task"], "state": "ready", "version": 2,
            "owner": lane["owner"], "repo": lane["repo"],
            "revision": SHA, "worktree": lane["worktree"],
            "attempt_count": 0, "dependencies": [],
        })
        worktrees.append(
            {"id": lane["worktree"], "repo": lane["repo"], "revision": SHA, "available": True}
        )
    return {
        "schema": "hstack-orca-wave-v1",
        "request": {**ids, "max_concurrent": 4, "lanes": lanes},
        "snapshot": {
            **ids, "captured_at": NOW.isoformat(), "runtime_ready": True,
            "coverage": {"tasks": True, "worktrees": True, "workers": True},
            "tasks": tasks, "worktrees": worktrees, "workers": [],
        },
    }


def result(payload):
    result = plan(payload, NOW)
    return [x["task"] for x in result["start_candidates"]], result["held"]


class TestWave(unittest.TestCase):
    def test_collects_independent_lanes_up_to_four(self):
        ready, held = result(fixture())
        self.assertEqual(ready, ["t0", "t1", "t2", "t3"])
        self.assertEqual(held, [{"task": "t4", "reason": "no verified concurrent capacity"}])

    def test_stale_or_incomplete_snapshot_blocks_everything(self):
        initial = fixture()
        for age in (-1, 91):
            payload = copy.deepcopy(initial)
            payload["snapshot"]["captured_at"] = (NOW - timedelta(seconds=age)).isoformat()
            with self.assertRaisesRegex(ValueError, "snapshot stale"):
                result(payload)
        initial["snapshot"]["coverage"]["workers"] = False
        with self.assertRaisesRegex(ValueError, "incomplete live"):
            result(initial)

    def test_runtime_and_coordinator_must_match(self):
        for field in ("runtime", "run", "coordinator"):
            p = fixture()
            p["snapshot"][field] = "wrong"
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                result(p)

    def test_blocked_child_and_other_lane_do_not_share_fate(self):
        p = fixture(3)
        p["snapshot"]["tasks"][0]["state"] = "waiting"
        p["snapshot"]["tasks"][1]["dependencies"] = ["t0"]
        self.assertEqual(result(p)[0], ["t2"])
        self.assertIn("not independently verified", result(p)[1][1]["reason"])

    def test_live_or_uncertain_worker_reserves_slot_and_never_restarts_same_task(self):
        for liveness in ("live", "starting", "unknown"):
            p = fixture()
            worker = copy.deepcopy(p["request"]["lanes"][0])
            worker.update(dispatch="dispatch-verified", liveness=liveness)
            p["snapshot"]["workers"] = [worker]
            planned = plan(p, NOW)
            self.assertEqual(planned["initial_capacity"], 3)
            self.assertEqual(result(p)[0], ["t1", "t2", "t3"])
            self.assertIn("use verified recovery", result(p)[1][0]["reason"])

    def test_unknown_worker_without_claims_blocks_whole_wave(self):
        p = fixture()
        p["snapshot"]["workers"] = [{"task": "another", "dispatch": "d", "liveness": "unknown"}]
        with self.assertRaisesRegex(ValueError, "invalid paths"):
            result(p)

    def test_exited_existing_attempt_requires_separate_recovery(self):
        p = fixture(2)
        p["snapshot"]["workers"] = [{"task": "t0", "dispatch": "d", "liveness": "exited"}]
        self.assertEqual(result(p)[0], ["t1"])
        self.assertIn("use verified recovery", result(p)[1][0]["reason"])

    def test_four_existing_workers_saturate_runtime_even_with_no_matching_lane(self):
        p = fixture()
        for i in range(4):
            p["snapshot"]["workers"].append({
                "task": f"other-{i}", "dispatch": f"d-{i}", "liveness": "live",
                "mode": "read_only", "paths": [], "contracts": [],
                "owner": f"another-{i}", "worktree": f"other-tree-{i}", "repo": "other/repo",
            })
        ready, held = result(p)
        self.assertFalse(ready)
        self.assertTrue(all(i["reason"] == "no verified concurrent capacity" for i in held))

    def test_each_owner_worktree_path_and_contract_only_once(self):
        for dimension in ("owner", "worktree", "paths", "contracts"):
            p = fixture(3)
            left, right = p["request"]["lanes"][:2]
            if dimension == "paths":
                right["paths"] = ["DOCS/WORK-0/file.md"]
            else:
                right[dimension] = left[dimension]
            if dimension in ("owner", "worktree"):
                p["snapshot"]["tasks"][1][dimension] = right[dimension]
            self.assertEqual(result(p)[0], ["t0", "t2"], dimension)
            self.assertEqual(len(result(p)[1]), 1)

    def test_paths_across_repos_can_run_but_contracts_across_repos_still_conflict(self):
        p = fixture(2)
        right = p["request"]["lanes"][1]
        right["repo"] = "separate/project"
        right["paths"] = p["request"]["lanes"][0]["paths"]
        p["snapshot"]["tasks"][1]["repo"] = right["repo"]
        p["snapshot"]["worktrees"][1]["repo"] = right["repo"]
        self.assertEqual(result(p)[0], ["t0", "t1"])
        right["contracts"] = p["request"]["lanes"][0]["contracts"]
        self.assertEqual(result(p)[0], ["t0"])

    def test_current_independent_dependency_evidence_is_required(self):
        p = fixture(2)
        first, second = p["snapshot"]["tasks"]
        first.update(state="done", verification={
            "passed": True, "reviewer": "bot:peer", "receipt": "evidence-1",
            "version": 2, "revision": SHA, "evidence_sha256": "b" * 64,
        })
        second["dependencies"] = ["t0"]
        self.assertEqual(result(p)[0], ["t1"])
        first["verification"]["reviewer"] = first["owner"].upper()
        self.assertFalse(result(p)[0])
        first["verification"]["reviewer"] = "bot:peer"
        first["verification"]["version"] = 1
        self.assertFalse(result(p)[0])

    def test_hash_staleness_and_unavailable_worktree_hold_only_that_lane(self):
        for change in ("unknown", "stale", "absent", "unavailable"):
            p = fixture(2)
            ws = p["snapshot"]["worktrees"][0]
            if change == "unknown":
                ws["revision"] = "unknown"
            elif change == "stale":
                ws["revision"] = "b" * 40
            elif change == "absent":
                p["snapshot"]["worktrees"].pop(0)
            else:
                ws["available"] = False
            self.assertEqual(result(p)[0], ["t1"], change)

    def test_requires_exact_free_and_authorized_local_intent(self):
        p = fixture()
        lanes = p["request"]["lanes"]
        lanes[0]["model"]["verified_free"] = False
        lanes[1]["authorization"]["no_external_effects"] = False
        lanes[2]["assignment"] = ""
        lanes[3]["intent"] = "attack"
        self.assertEqual(result(p)[0], ["t4"])

    def test_rejects_duplicate_task_ids_case_insensitively(self):
        p = fixture(2)
        p["request"]["lanes"][1]["task"] = "T0"
        with self.assertRaisesRegex(ValueError, "duplicate requested task"):
            result(p)

    def test_does_not_emit_arbitrary_executable_fields(self):
        p = fixture(1)
        p["request"]["lanes"][0]["model"]["command"] = "not an accepted field"
        p["request"]["lanes"][0]["argv"] = ["also not allowed"]
        r = plan(p, NOW)
        self.assertFalse(r["writes_performed"])
        self.assertEqual(r["dispatches_started"], 0)
        self.assertNotIn("argv", r["start_candidates"][0])
        self.assertNotIn("command", r["start_candidates"][0]["model"])

    def test_cli_fresh_disjoint_fixture_returns_candidates_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fresh.json"
            p = fixture(3)
            p["snapshot"]["captured_at"] = datetime.now(timezone.utc).isoformat()
            p["snapshot"]["tasks"][1]["state"] = "waiting"
            path.write_text(json.dumps(p), encoding="utf-8")
            original = path.read_bytes()
            got = subprocess.run([sys.executable, str(Path(__file__).with_name("plan.py")), str(path)],
                                 cwd=temp, capture_output=True, text=True, check=True)
            receipt = json.loads(got.stdout)
            self.assertEqual([x["task"] for x in receipt["start_candidates"]], ["t0", "t2"])
            self.assertEqual(receipt["held"], [{"task": "t1", "reason": "task state is waiting"}])
            self.assertEqual(receipt["dispatches_started"], 0)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(list(Path(temp).iterdir()), [path])

    def test_cli_duplicate_json_fails_and_keeps_no_dispatches(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "request.json"
            path.write_text('{"schema":"x","schema":"y"}', encoding="utf-8")
            got = subprocess.run([sys.executable, str(Path(__file__).with_name("plan.py")), str(path)],
                                 capture_output=True, text=True, check=False)
            result = json.loads(got.stdout)
            self.assertEqual(got.returncode, 2)
            self.assertEqual(result["start_candidates"], [])
            self.assertIn("duplicate JSON key", result["reason"])


if __name__ == "__main__":
    unittest.main()

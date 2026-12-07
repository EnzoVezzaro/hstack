#!/usr/bin/env python3
"""Read-only HSTACK finish and recovery preflight for one Git task."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BLOCKERS = {"dependency", "access", "owner-approval", "human-only", "policy"}
HEX = re.compile(r"[0-9a-f]{64}")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def word(value, label):
    require(isinstance(value, str) and bool(value.strip()), f"missing {label}")
    return value.strip()


def integer(value, lo, hi, label):
    require(type(value) is int and lo <= value <= hi, f"invalid {label}")
    return value


def unique(values):
    result = {}

    def store(key, value):
        require(key not in result, "duplicate key in manifest")
        result[key] = value

    for key, value in values:
        store(key, value)
    return result


def load(path):
    obj = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    require(isinstance(obj, dict), "expected a JSON object")
    return obj


def plan_digest(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False).encode()).hexdigest()


def deadline(value):
    stamp = datetime.fromisoformat(word(value, "deadline").replace("Z", "+00:00"))
    require(stamp.tzinfo is not None, "deadline must include timezone")
    return stamp


def local_head(repo):
    def git(*args):
        return subprocess.check_output(
            ["git", "-c", "core.fsmonitor=false", "-C", str(repo), *args], text=True,
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"}, timeout=15,
            stderr=subprocess.DEVNULL,
        ).strip()

    require(Path(git("rev-parse", "--show-toplevel")).resolve() == repo, "not Git root")
    revision = git("rev-parse", "--verify", "HEAD")
    clean = not git("status", "--porcelain=v1", "--untracked-files=all",
                    "--ignore-submodules=none")
    return revision, clean


def verified(criterion, receipts, revision, plan_sha, owner, root):
    item = receipts.get(criterion)
    if (not isinstance(item, dict) or item.get("revision") != revision
            or item.get("plan_sha256") != plan_sha):
        return False
    reviewer = item.get("verifier")
    if not isinstance(reviewer, str) or not reviewer.strip() or reviewer.strip().casefold() == owner.casefold():
        return False
    expected = item.get("sha256")
    path = item.get("artifact")
    if item.get("passed") is not True or not isinstance(expected, str) or not HEX.fullmatch(expected):
        return False
    if not isinstance(path, str) or Path(path).is_absolute() or ".." in Path(path).parts:
        return False
    candidate = (root / path).resolve()
    if not candidate.is_relative_to(root) or not candidate.is_file():
        return False
    with candidate.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == expected


def evaluate(plan, checkpoint, version, revision, clean, evidence_dir, now):
    task = word(plan.get("task"), "task")
    owner = word(plan.get("owner"), "owner")
    criteria = plan.get("criteria")
    require(isinstance(criteria, dict) and bool(criteria), "missing acceptance criteria")
    for key, detail in criteria.items():
        word(key, "criterion ID")
        word(detail, "criterion")
    maximum = integer(plan.get("max_rounds"), 1, 30, "round limit")
    stall_limit = integer(plan.get("stall_rounds"), 1, maximum, "stall limit")
    until = deadline(plan.get("deadline"))
    require(checkpoint.get("task") == task, "checkpoint belongs to a different task")
    plan_sha = plan_digest(plan)
    require(checkpoint.get("plan_sha256") == plan_sha, "checkpoint plan changed")
    checkpoint_version = integer(checkpoint.get("task_version"), 1, 2**53, "checkpoint task version")
    require(checkpoint_version == version, "checkpoint task version is stale")
    require(checkpoint.get("revision") == revision, "checkpoint Git revision is stale")
    mode = checkpoint.get("status")
    require(mode in ("idle", "active", "blocked", "cancelled"), "unknown task status")
    rounds = checkpoint.get("rounds")
    require(isinstance(rounds, list) and len(rounds) <= maximum, "invalid round history")
    best = len(criteria)
    stalled = 0
    for number, entry in enumerate(rounds, start=1):
        require(isinstance(entry, dict) and type(entry.get("number")) is int
                and entry["number"] == number, "invalid round sequence")
        pending = integer(entry.get("unverified"), 0, len(criteria), "unverified criterion count")
        word(entry.get("receipt"), "round receipt")
        if pending < best:
            best, stalled = pending, 0
        else:
            stalled += 1

    receipts = checkpoint.get("evidence")
    require(isinstance(receipts, dict) and receipts.keys() <= criteria.keys(), "unknown evidence criterion")
    unresolved = [key for key in sorted(criteria)
                  if not clean or not verified(key, receipts, revision, plan_sha, owner, evidence_dir)]
    base = {"task": task, "expected_version": version, "revision": revision,
            "unverified": unresolved, "writes_performed": False}

    def state(action, why, **extras):
        return {**base, "action": action, "reason": why, **extras}

    if mode == "cancelled":
        return state("hold", "task cancelled")
    if mode == "active":
        return state("observe", "active owner; do not dispatch a duplicate")
    if mode == "blocked":
        blocker = checkpoint.get("blocker")
        require(isinstance(blocker, dict) and blocker.get("kind") in BLOCKERS, "invalid blocker")
        word(blocker.get("evidence"), "blocker evidence")
        return state("hold", blocker["kind"], next_check=word(blocker.get("next_check"), "next check"))
    require("blocker" not in checkpoint, "resolve or record the blocker before continuing")
    if not unresolved:
        return state("ready_for_manual_closeout", "current acceptance evidence complete")
    if now >= until:
        return state("hold", "deadline reached; task remains open")
    if len(rounds) >= maximum:
        return state("hold", "round budget exhausted; task remains open")
    if stalled >= stall_limit:
        return state("hold", "no verified progress; diagnose before continuing")
    action = word(checkpoint.get("next_action"), "bounded next action")
    return state("continue_one", "acceptance evidence incomplete",
                 owner=owner, next_action=action, round=len(rounds) + 1)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--plan", type=Path, required=True)
    cli.add_argument("--plan-digest", action="store_true", help="print the canonical plan SHA-256")
    cli.add_argument("--checkpoint", type=Path)
    cli.add_argument("--repo", type=Path)
    cli.add_argument("--evidence-dir", type=Path)
    cli.add_argument("--task-version", type=int)
    args = cli.parse_args()
    if not args.plan_digest and any(v is None for v in (args.checkpoint, args.repo,
                                                       args.evidence_dir, args.task_version)):
        cli.error("checking requires --checkpoint, --repo, --evidence-dir and --task-version")
    try:
        plan = load(args.plan)
        if args.plan_digest:
            print(plan_digest(plan))
            return 0
        integer(args.task_version, 1, 2**53, "task version")
        root = args.evidence_dir.resolve(strict=True)
        require(root.is_dir(), "evidence directory is missing")
        revision, clean = local_head(args.repo.resolve(strict=True))
        result = evaluate(plan, load(args.checkpoint), args.task_version,
                          revision, clean, root, datetime.now(timezone.utc))
    except (TypeError, ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(json.dumps({"action": "hold", "reason": str(exc), "writes_performed": False}))
        return 2
    print(json.dumps(result))
    return {"ready_for_manual_closeout": 0, "hold": 2}.get(result["action"], 1)


if __name__ == "__main__":
    sys.exit(main())

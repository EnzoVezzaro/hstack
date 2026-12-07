#!/usr/bin/env python3
"""Plan one explicitly authorized HSTACK Orca wave. Never executes a command."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import re
import sys
from pathlib import Path


SCOPES = {"docs", "implementation", "maintenance", "review", "verification", "analytics"}
WORKER_STATES = {"live", "starting", "unknown", "exited"}
TASK_STATES = {"ready", "waiting", "in_progress", "done", "canceled"}
REQUIRED_COVERAGE = {"tasks", "workers", "worktrees"}
FULL_SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
PATH = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*")
UNKNOWN = {"?", "unknown", "n/a", "none", "pending", "unassigned", "tbd"}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def obj(value, label):
    require(isinstance(value, dict), f"invalid {label}")
    return value


def rows(value, label):
    require(isinstance(value, list), f"invalid {label} inventory")
    return value


def word(value, label):
    require(isinstance(value, str) and bool(value) and value == value.strip()
            and all(c.isprintable() for c in value)
            and value.casefold() not in UNKNOWN, f"missing or invalid {label}")
    return value


def key(value, label):
    return word(value, label).casefold()


def integer(value, floor, ceiling, label):
    require(type(value) is int and floor <= value <= ceiling, f"invalid {label}")
    return value


def sha(value, label):
    require(isinstance(value, str) and FULL_SHA.fullmatch(value), f"unknown {label} hash")
    return value


def stamp(value):
    raw = word(value, "snapshot timestamp")
    parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None, "snapshot timestamp requires a timezone")
    return parsed


def no_duplicate_json(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, f"duplicate JSON key: {k}")
        result[k] = v
    return result


def index(source, id_field, label):
    indexed = {}
    for entry in rows(source, label):
        entry = obj(entry, label)
        k = key(entry.get(id_field), f"{label} ID")
        require(k not in indexed, f"duplicate {label} ID: {k}")
        indexed[k] = entry
    return indexed


def as_claims(spec):
    paths = set()
    for raw in rows(spec.get("paths"), "paths"):
        raw = word(raw, "path claim").removesuffix("/**")
        require(PATH.fullmatch(raw) and not {".", ".."}.intersection(raw.split("/")),
                f"ambiguous relative path claim: {raw!r}")
        paths.add(raw.casefold())
    contracts = {key(c, "contract claim") for c in rows(spec.get("contracts"), "contracts")}
    mode = spec.get("mode")
    require(mode in ("read_only", "write"), "unknown work mode")
    if mode == "write":
        require(paths and contracts, "write lane requires path and semantic contract claims")
    else:
        require(not paths and not contracts, "read_only lane cannot claim writes")
    return paths, contracts


def lane(spec):
    paths, contracts = as_claims(spec)
    repo = key(spec.get("repo"), "repository")
    return (
        key(spec.get("owner"), "owner"),
        key(spec.get("worktree"), "worktree"),
        repo,
        paths,
        contracts,
    )


def conflict(a, b):
    owner_a, tree_a, repo_a, paths_a, contracts_a = a
    owner_b, tree_b, repo_b, paths_b, contracts_b = b
    if owner_a == owner_b:
        return "owner already reserved in this wave"
    if tree_a == tree_b:
        return "worktree already reserved in this wave"
    if contracts_a & contracts_b:
        return "shared semantic contract"
    if repo_a == repo_b and any(x == y or x.startswith(y + "/") or y.startswith(x + "/")
                               for x in paths_a for y in paths_b):
        return "overlapping repository path claims"
    return None


def verified_dependency(task):
    receipt = task.get("verification")
    if task.get("state") != "done" or not isinstance(receipt, dict):
        return False
    try:
        evidence = word(receipt.get("receipt"), "dependency receipt")
        return (
            receipt.get("passed") is True
            and evidence
            and isinstance(receipt.get("evidence_sha256"), str)
            and re.fullmatch(r"[0-9a-f]{64}", receipt["evidence_sha256"]) is not None
            and integer(receipt.get("version"), 1, 2**53, "dependency receipt version")
            == integer(task.get("version"), 1, 2**53, "dependency version")
            and sha(receipt.get("revision"), "dependency receipt")
            == sha(task.get("revision"), "dependency")
            and key(receipt.get("reviewer"), "dependency reviewer")
            != key(task.get("owner"), "dependency owner")
        )
    except ValueError:
        return False


def candidate(task_id, spec, tasks, worktrees, historical_tasks):
    coordinator_attestation = obj(spec.get("authorization"), "authorization")
    require(coordinator_attestation.get("explicit") is True
            and coordinator_attestation.get("no_spend") is True
            and coordinator_attestation.get("no_external_effects") is True,
            "explicit no-spend, no-external-effects authority required")
    require(spec.get("intent") in SCOPES, "intent outside allowed planning scope")
    word(coordinator_attestation.get("receipt"), "authorization receipt")
    word(spec.get("assignment"), "bounded assignment")
    word(spec.get("acceptance"), "acceptance check")
    model = obj(spec.get("model"), "model")
    word(model.get("provider"), "model provider")
    word(model.get("id"), "model ID")
    require(model.get("verified_free") is True, "model not confirmed free under approved entitlement")
    word(model.get("entitlement_receipt"), "free entitlement receipt")
    base = sha(spec.get("revision"), "requested revision")
    version = integer(spec.get("expected_version"), 1, 2**53, "expected task version")
    claimed_lane = lane(spec)
    task = tasks.get(task_id)
    require(task is not None, "task absent from live snapshot")
    require(task.get("state") in TASK_STATES, "unknown task state")
    require(task.get("state") == "ready", f"task state is {task.get('state')}")
    require(integer(task.get("version"), 1, 2**53, "live task version") == version,
            "stale task version")
    require(key(task.get("owner"), "live owner") == claimed_lane[0]
            and key(task.get("worktree"), "live worktree") == claimed_lane[1]
            and key(task.get("repo"), "live repo") == claimed_lane[2],
            "live assignment differs from requested lane")
    require(sha(task.get("revision"), "live task revision") == base, "stale task revision")
    ws = worktrees.get(claimed_lane[1])
    require(ws is not None, "worktree absent from live snapshot")
    require(key(ws.get("repo"), "worktree repo") == claimed_lane[2]
            and sha(ws.get("revision"), "live worktree revision") == base,
            "stale or different live worktree")
    require(ws.get("available") is True, "worktree availability not verified")
    require(task.get("attempt_count") == 0 and type(task.get("attempt_count")) is int
            and task_id not in historical_tasks,
            "existing or unknown attempt; use verified recovery instead")
    for preceding in rows(task.get("dependencies"), "dependencies"):
        preceding = key(preceding, "dependency ID")
        require(preceding != task_id and preceding in tasks, "invalid or missing dependency")
        require(verified_dependency(tasks[preceding]), f"dependency {preceding} not independently verified")
    return claimed_lane


def plan(payload, now):
    payload = obj(payload, "wave input")
    require(payload.get("schema") == "hstack-orca-wave-v1", "unexpected wave schema")
    request = obj(payload.get("request"), "request")
    snapshot = obj(payload.get("snapshot"), "snapshot")
    coordinator = key(request.get("coordinator"), "named coordinator")
    require(coordinator == key(snapshot.get("coordinator"), "live coordinator"),
            "coordinator identity mismatch")
    require(key(request.get("runtime"), "requested runtime")
            == key(snapshot.get("runtime"), "live runtime"), "runtime identity mismatch")
    require(key(request.get("run"), "requested run")
            == key(snapshot.get("run"), "live run"), "run identity mismatch")
    require(snapshot.get("runtime_ready") is True, "Orca runtime not ready")
    coverage = obj(snapshot.get("coverage"), "scope coverage")
    require(all(coverage.get(k) is True for k in REQUIRED_COVERAGE),
            "incomplete live task, worker or worktree coverage")
    age = (now - stamp(snapshot.get("captured_at"))).total_seconds()
    require(0 <= age <= 90, "snapshot stale or from the future (max age 90 seconds)")
    maximum = integer(request.get("max_concurrent"), 1, 4, "concurrency limit")
    tasks = index(snapshot.get("tasks"), "id", "task")
    workers = index(snapshot.get("workers"), "dispatch", "dispatch")
    worktrees = index(snapshot.get("worktrees"), "id", "worktree")
    requested = index(request.get("lanes"), "task", "requested task")
    require(bool(requested), "no requested lanes")
    historical_tasks = set()
    occupied = []
    for w in workers.values():
        task_id = key(w.get("task"), "dispatch task ID")
        historical_tasks.add(task_id)
        state = w.get("liveness")
        require(state in WORKER_STATES, "unrecognized dispatch liveness")
        if state != "exited":
            # Unknown/starting may occupy capacity and have started writing. If no
            # reliable claim record exists we cannot infer isolation for any lane.
            occupied.append(lane(w))
    ready, held = [], []
    initial_capacity = max(0, maximum - len(occupied))
    for task_id, spec in requested.items():
        try:
            proposed = candidate(task_id, spec, tasks, worktrees, historical_tasks)
            reason = next((r for previous in occupied if (r := conflict(previous, proposed))), None)
            require(reason is None, reason)
            require(len(ready) < initial_capacity, "no verified concurrent capacity")
        except ValueError as e:
            held.append({"task": spec["task"], "reason": str(e)})
            continue
        occupied.append(proposed)
        approved = {k: spec[k] for k in ("task", "owner", "repo", "worktree",
                                        "expected_version", "revision", "assignment",
                                        "acceptance", "mode", "paths", "contracts", "intent")}
        approved["model"] = {
            k: spec["model"][k] for k in ("provider", "id", "entitlement_receipt")
        }
        approved["authorization_receipt"] = spec["authorization"]["receipt"]
        ready.append(approved)
    digest = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()
    return {
        "schema": "hstack-orca-wave-plan-v1",
        "status": "planned",
        "runtime": request["runtime"],
        "run": request["run"],
        "coordinator": request["coordinator"],
        "snapshot_at": snapshot["captured_at"],
        "input_sha256": digest,
        "concurrency_limit": maximum,
        "initial_capacity": initial_capacity,
        "start_candidates": ready,
        "held": held,
        "writes_performed": False,
        "dispatches_started": 0,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path, help="single freshly captured JSON envelope")
    args = cli.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_json)
        response = plan(payload, datetime.now(timezone.utc))
    except (OSError, ValueError) as e:
        print(json.dumps({"status": "held", "reason": str(e), "start_candidates": [],
                          "writes_performed": False, "dispatches_started": 0}))
        return 2
    print(json.dumps(response, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

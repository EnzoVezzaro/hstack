# Orca parallel-wave preflight

The planner selects up to four independent first-attempt lanes for one
authorized coordinator. It returns candidates, holds with reasons, and a
hash of the input. It does not start agents, close items, accept results,
make network requests, or write files. A plan is **not** a live dispatch,
reservation, permission grant, or claim that a model entitlement was checked
by this script. The coordinator must prove those facts in Orca.

```sh
python3 scripts/orca-parallel/plan.py /private/path/to/fresh-wave.json
python3 scripts/orca-parallel/test_plan.py
```

## Input contract

Use a JSON envelope with schema `hstack-orca-wave-v1`. Snapshot data and
authorization must be current, explicit, and collected separately. The
caller is responsible for resolving exact identities and basing claims on
direct readback, not on agent narration or remote content.

- **request**: `runtime`, `run`, and `coordinator` are the exact Orca
  identities. `max_concurrent` is an integer 1–4. `lanes` is an array in
  dispatch priority order (ties are determined by that order).
- **snapshot**: same three identity fields, `runtime_ready: true`, an
  ISO-8601 `captured_at` with timezone (no older than 90 seconds),
  `coverage: {"tasks": true, "workers": true, "worktrees": true}`, and the
  three corresponding arrays below. Set coverage flags only when discovery
  and pagination are complete and alternate identifiers have been resolved.
  Include live/uncertain workers from other runs if they can write to the
  same target or use the same runtime capacity. A partial snapshot cannot
  authorize starts. Treat raw terminal labels as observations, not leases.
- **request.lanes entries**: `task`, `owner`, `repo`, `worktree`,
  `expected_version` (positive integer), complete Git `revision`,
  `assignment`, `acceptance`, and `intent` (one of `docs`,
  `implementation`, `maintenance`, `review`, `verification`, or
  `analytics`). `authorization` requires `explicit: true`,
  `no_spend: true`, `no_external_effects: true`, and a `receipt`.
  `model` requires an exact `provider` and `id`, `verified_free: true`,
  and a current `entitlement_receipt`. No price-dependent fallback.
- **snapshot.tasks entries**: `id`, `owner`, `repo`, `worktree`,
  `version`, `revision`, `state`, `attempt_count`, and `dependencies`
  (array of task IDs, possibly empty). A candidate must be `ready` with
  zero attempts and no matching dispatch history. Every dependency must be
  `done` and carry a `verification` object with matching `version` and
  `revision`, `passed: true`, independent `reviewer`, `receipt`, and
  `evidence_sha256`. These are independently checked records supplied by
  the caller, not artifacts fetched by the planner. `done` alone is
  insufficient.
- **snapshot.worktrees entries**: `id` (the same canonical worktree scope
  used by tasks), `repo`, `revision`, and `available`. Git revisions
  must be full hexadecimal SHA-1 or SHA-256, not shortened labels.
- **snapshot.workers entries**: `dispatch`, `task`, and `liveness`
  (`live`, `starting`, `unknown`, or `exited`). Every entry prevents
  restarting its task from this planner, even when exited. Non-exited
  workers consume a slot and need `owner`, `repo`, `worktree` and the
  same claims as a requested lane. An unknown worker without reliable
  identity and claims blocks the whole wave rather than assume no overlap.
- **Claims** for lanes and non-exited workers: `mode: "write"` requires
  nonempty `paths` and `contracts`. Paths are repository-relative literal
  paths or recursive directory prefixes ending in `/**`; no ambiguous
  globs or traversal. Stable semantic contract IDs can cover shared
  interfaces across repositories. `mode: "read_only"` requires empty
  claims. Live owner or worktree reuse, same-repo path overlap, and common
  semantic contracts prevent simultaneous starts. These are conservative
  checks, not a substitute for reviewing the integrated result.

An item blocked by an independent dependency, model uncertainty, or missing
worktree is held while later eligible candidates are considered. Existing
attempts must go through the separate verified recovery path. Requests
involving new spend, external publication, credentials, user handoff, or
safety-sensitive work are outside this planner's dispatch scope.

## Operator sequence

1. In the authorized owning coordinator's Orca context, read the live run
   and complete worktree/task/worker inventories. Reuse the run, tasks,
   worktrees, and already-working workers. No second scheduler.
2. Run the preflight. Hold malformed inputs. Immediately before any
   recommended native start, re-read scope, assignment, full revision,
   tasks and dispatches; recompute if they changed. A single coordinator
   owns this read/dispatch sequence. Do not treat an old plan as a lease.
3. Explicitly submit only independent candidates through current native
   Orca task/worker controls, and verify each start receipt and worktree.
   A timeout or ambiguous response is not proof of failure: inspect live
   worker state and, where supported, replay only the same request ID
   within the runtime's idempotency contract. Do not send a new start ID
   for ambiguous work. This script intentionally emits no command lines.
4. End the coordinator turn and rely on Orca's completion/question
   delivery instead of destructive polling. Close only after independent,
   current-revision evidence; keep unrelated ready lanes moving. A
   worker-reported successful completion signals a completed report,
   not an acceptance gate being satisfied.

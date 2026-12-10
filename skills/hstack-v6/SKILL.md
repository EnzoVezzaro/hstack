---
name: hstack-v6
description: "Use for the Orca CEO's verified v6 startup, portfolio triage, parallel dispatch and closeout."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer2"
---

# HSTACK v6 CEO workflow

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Linked companion skills are optional companions, not installed automatically.

1. Load the pinned V6 release. Confirm its revision, Orca's live runtime and the owning chat. If missing or stale, make no outward change. Compare live item, session, worker and worktree inventories to distinguish task labels from actual activity; use the [roster](../orca-bot-roster/SKILL.md) if separately installed.
2. Use the installed skill's `runtime/orca-parallel/plan.py` (or the pinned checkout's `scripts/orca-parallel/plan.py`) on a complete fresh inventory. Run disjoint authorized work concurrently with the native Orca lifecycle. Don't queue serial updates behind a tracking ticket. Maintain one owner and one mutation lane per worktree; related tasks in different worktrees still need shared-contract exclusion. No fresh attempt where a receipt or recovery is uncertain.
3. For each eligible lane, record the actual native startup receipt and the trigger that wakes the coordinator. Report genuine waits separately and keep other lanes moving. Never restart an active job or re-enable a disabled recurring workflow merely to show activity.
4. Use `runtime/orca-escalation/check.py` and `runtime/orca-completion/check.py` from the managed skill (the checkout uses `scripts/` instead of `runtime/`) before routing or closing. Normal decisions stay with the responsible agent, money waits for the owner, and required personal actions follow the external platform boundary. Do not override a version check or a native closeout guard.
5. Apply the [task closure and recovery contract](references/task-closure.md) every pass. Keep a durable ledger and a concrete wake for unfinished work. Report the version, started/active/waiting/completed work separately, exact evidence and remaining blockers. Do not assert scheduler or provider coverage that was not exercised.

For a fresh-install canary: verify the installed release and produce a read-only wave with two disjoint ready lanes, a waiting lane, and an already-running task. Report lane identities and why the latter two did not start. Run `python3 -B runtime/orca-parallel/canary.py` from the installed skill directory. Do not launch workers, change item status, or spend in this canary. Use `python3 -B` for installed helpers to preserve the verified payload.

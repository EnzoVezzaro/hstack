# HSTACK v5 to v6: implemented transition

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="../../assets/h-stack-banner.png">
    <img src="../../assets/h-stack-loop.gif" alt="H Stack banner: camo blocks with code, notes, a brain, and game panels connected by a pulsing gold path" width="90%">
  </picture>
</p>

> Promotion notes for the already tagged v6.0.1 implementation. This document does not create a new release, tag, or version. For the complete change reference with a source-to-claim map, see [HSTACK v5 to v6: what changed](hstack-v5-to-v6-comprehensive.md).

HSTACK v6 changes the active operating model from a general multi-repo skills playbook to a bounded CEO workflow for the supported live Orca backend. It treats Orca as the system of record and executor, and HSTACK as policy for planning, ownership, evidence, and closeout. V5 remains a historical and rollback reference.

## What changed in the implementation

- **Orca portfolio coordination:** the `hstack-v6` skill uses live, fully paged work, worker, task, and worktree state, and requires an owning coordinator for dispatch.
- **Bounded parallel planning:** `scripts/orca-parallel/plan.py` identifies eligible independent lanes, applies a default cap of four concurrent starts, and holds overlapping or dependent work.
- **Verified lifecycle:** completion and escalation checkers enforce evidence and ownership/version guards; the worker's completion message alone does not close work.
- **Scoped installation and recovery:** `scripts/install/install-ceo-v6.sh` stages and activates a pinned managed skill for one CEO, reports status, and supports managed-skill rollback.
- **V6 documentation:** the repository promotes v6 guidance, updates skill references and routing maps, and retains V5 material as historical context.

## Implemented workflow

```mermaid
flowchart LR
  O[Owner request and scope] --> C[Orca coordinator reads live inventory]
  C --> P[HSTACK policy plans ready independent lanes]
  P -->|authorized, disjoint| D[Orca dispatches and records startup]
  P -->|blocked or shared dependency| W[Keep owned wait with next wake]
  D --> X[Workers change bounded worktrees]
  X --> V[Completion and escalation guards]
  V -->|revision evidence accepted| R[Orca closeout]
  V -->|missing evidence or blocker| W
```

The flow documents the current Orca implementation. It does not claim a runtime-neutral actor fleet, automatic scheduling, connector authority, or performance gains. The runtime-neutral actors and composition documents under `docs/proposals/` remain proposals.

## Source evidence and scope

- `VERSION` is `6.0.1`. Tag `v6.0.1` is a lightweight tag (no annotated tag object) that resolves directly to commit `fcd13c5` (`Release HSTACK v6.0.1 with verified Orca CEO cutover`), which is also the `origin/main` commit inspected for this promotion.
- `docs/hstack-v6.md` describes HSTACK policy, Orca execution, the five operating layers, and dispatch/completion rules.
- `docs/hstack-v6-cutover.md` documents the pinned CEO install, live runtime checks, canary limits, and rollback.
- The implementation is present in `skills/hstack-v6/SKILL.md`, `scripts/orca-parallel/`, `scripts/orca-completion/`, `scripts/orca-escalation/`, and `scripts/install/install-ceo-v6.sh`.
- The release commit adds `VERSION`, v6 documentation, reference migrations, installer and runtime helpers, and validation coverage. Existing commit history identifies the main implementation commits `886cb91` (v6 operating model) and `f678a55` (scoped CEO cutover).
- The release notes and docs explicitly exclude runtime-neutral actors, automatic schedule activation, and a comparable v5/v6 performance claim.

## Distribution status

This is copy and artwork preparation for owner review. Nothing in this file indicates that v6.0.1 was newly published or that any channel has been contacted.


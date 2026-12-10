# HSTACK v5 to v6: what changed

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="../../assets/h-stack-banner.png">
    <img src="../../assets/h-stack-loop.gif" alt="H Stack banner: camo blocks with code, notes, a brain, and game panels connected by a pulsing gold path" width="90%">
  </picture>
</p>

> This is a reference for the change from the HSTACK v5 line to the already published **v6.0.1** implementation. It is documentation only. It does not create a release, tag, or version. Every claim below points to a tracked repository path; the [source-to-claim map](#source-to-claim-map) lists them together.

## Provenance and scope

| Item | Value | How it was checked |
| --- | --- | --- |
| Implemented v6 release | `v6.0.1`, the lightweight tag on merge commit `fcd13c5` (`Release HSTACK v6.0.1 with verified Orca CEO cutover`, 2026-12-07; parents `98f1395` on main and `f678a55`) | `git rev-list -n1 v6.0.1`, `git cat-file -t v6.0.1` returns `commit`; GitHub marked release "HSTACK v6.0.1" Latest when this historical record was prepared |
| `VERSION` file | `6.0.1` (added in `886cb91`, released by `fcd13c5`) | `VERSION`, `git log --diff-filter=A` |
| Main implementation commits | `886cb91` (v6 as the default Orca operating model), `f678a55` (scoped CEO install and cutover), plus merged guards `8d56852` (escalation, #22) and `8d2fad0` (verified completion and recovery, #25) | `git log v5.3.0..fcd13c5` |
| Last v5 release | `v5.3.0` (annotated tag on `a3f2992`, GitHub release 2026-11-22) | `git for-each-ref refs/tags/v5.3.0`, `gh release list` |
| Earlier `v6.0.0` tag | Annotated tag on `5d89734` (2026-11-22, "docs: update README release notes for v6.0.0"). That commit predates `v5.3.0` and has no GitHub release. This document does not treat it as the v6 implementation. | `git for-each-ref refs/tags/v6.0.0`, `git merge-base` |
| This document | Added on the `docs/v6-promotion` branch (PR #28), which changes only documentation and images | `git diff fcd13c5..docs/v6-promotion --stat` |

Commit references below name the commit that introduced a file or change; all of them are ancestors of `fcd13c5`.

"V5" below means the operating model documented in [`docs/hstack-v5.md`](../hstack-v5.md) through `v5.3.0`. "V6" means what `v6.0.1` implements. Proposals under [`docs/proposals/`](../proposals/) and the RFC documents are **not** part of v6.0.1 unless a section says so.

## Summary

V5 was a multi-repo skills playbook: a set of reusable Agent Skills, a five-layer role map, and a model-routing rule ("expensive intelligence makes decisions, cheap intelligence does the work"). Its own reference states that roles and tiers "define responsibilities, **not** proof of active Orca sessions, connected tools, or available models".

V6 keeps the skills, the routing rule, and the multi-repo discipline, and adds an operating workflow for one supported live backend, Orca. HSTACK becomes the *policy* (plan, own, prove, close out) and Orca becomes the *system of record and executor*. The workflow is backed by checked-in, read-only preflight scripts with regression tests: a bounded parallel-wave planner, a completion and recovery checker, an escalation router, and a scoped installer with rollback for one CEO agent.

| Area | V5 (through v5.3.0) | V6 (v6.0.1) |
| --- | --- | --- |
| What HSTACK is | Skills playbook and role map | Policy for an Orca-backed CEO workflow; skills retained |
| Source of truth for live work | Orca is the orchestrator; roles are "not proof of active Orca sessions", so live assignments are checked in Orca | Orca: fully paged item, run, task, worker, and worktree inventory |
| Who dispatches | Directors delegate by role through Orca | Only the owning, authorized Orca coordinator |
| Parallel work | No checked-in planner or concurrency cap at `v5.3.0` | Wave planner, 1–4 concurrent starts, running work counts toward the cap |
| Dependencies and overlaps | Left to the skill contract and the director; no preflight script | Held with a reason; overlapping paths, shared contracts and unverified dependencies do not start |
| Definition of done | Skill contract asks for evidence on the reported revision | Same, plus a completion checker that verifies per-criterion evidence against a clean, exact Git revision before manual closeout |
| Escalation | Model-tier escalation on repeated failure or high stakes | Tier escalation retained; a separate status router decides who owns a blocker and when the owner is notified |
| Install | `npx skills add` / clone; per-skill copies | Same for skills, plus a pinned, staged, single-CEO install with status and rollback |
| Bundled skill references | `references/hstack-v5.md` in each skill | `references/hstack-v6.md` in each skill; V5 doc kept in `docs/` as history |
| Catalog size | 62 skills at `v5.3.0` | 65 skills at `v6.0.1` (adds `hstack-v6`, `orca-bot-roster`, `seo`) |

## Operating model

**V5.** [`docs/hstack-v5.md`](../hstack-v5.md) defines five layers: a personal assistant (Codex / ChatGPT), Orca as orchestrator, directors (Claude Code, Codex, OpenCode Go), supervisors and workers on free-first models, and browser and computer operators. The principles are "expensive intelligence makes decisions", "agents delegate, verify, and report back", and "humans stay in control". The page is now marked "Historical V5 reference, retained for rollback and context".

**V6.** [`docs/hstack-v6.md`](../hstack-v6.md) restates the layers as operating responsibilities:

1. Owner interface: resolve scope, budget, and authorizations. A Dot or desktop assistant can submit a scoped handoff and report verified outcomes, but is "not a second worker scheduler".
2. Orca coordinator: read a current, fully paged inventory and maintain run, task, and dispatch records.
3. CEO / directors: decide deliverables, assign each eligible independent lane in the same wave, and record proof of startup.
4. Workers / independent reviewers: change only the owned worktree and return evidence against the exact revision.
5. Browser and desktop: act only with a verified session or connector for the authorized task.

[`docs/hstack-v6-cutover.md`](../hstack-v6-cutover.md) names the components and their limits: OpenAI Dot (owner interaction, must not start a duplicate Orca run), HSTACK policy (validate decisions, plan waves, verify completion, route escalation; must not write through a guessed API), the Orca live coordinator (owns items, runs, tasks, workers and resource lifetime), and an independent acceptor (must not accept an author's claim or a stale test result).

## Roles and ownership

- **One owner per lane.** Each lane declares its owner, worktree or access scope, dependencies, and acceptance proof (`docs/hstack-v6.md`, step 2). The `hstack-v6` skill keeps "one owner and one mutation lane per worktree" (`skills/hstack-v6/SKILL.md`, step 2).
- **Dispatch authority.** Only the owning, authorized Orca coordinator dispatches (`docs/hstack-v6.md`, step 3). The planner's input must match the live coordinator, runtime, and run identities, or it refuses (`scripts/orca-parallel/plan.py`).
- **Roster.** The new [`orca-bot-roster`](../../skills/orca-bot-roster/SKILL.md) skill reports one row per bot with status, evidence, real blocker, and next action, and states that "a Working label, idle pane or old message is not proof of a currently executing turn".
- **Model tiers unchanged.** The owner / assistant / T3–T0 tiers and the "start low, escalate one tier" rule are retained; `docs/model-routing.md` now says the rule is "retained in V6", and each skill's role section is titled "HStack V6 role".
- **Owner approvals unchanged.** Spending still waits for the owner; ordinary operational decisions stay with the responsible agent (`docs/hstack-v6.md`, step 4; `docs/hstack-v6-cutover.md`).

## Task and worker lifecycle

From `docs/hstack-v6.md` and `skills/hstack-v6/SKILL.md`:

1. Read live project, worktree, item, run, and worker state. Separate records *labeled* active from an actually observed worker. Missing or truncated inventory fails closed.
2. Plan a wave on a complete, fresh inventory (next section).
3. A run is a durable inbox and namespace, not a scheduler; creating a task does not start it. Start independent ready work in one wave, match each start receipt to its task, and observe actual startup.
4. If delivery is ambiguous, read back first and reuse only the original replay token; never start a duplicate session.
5. Report started, active, waiting, and completed work separately. Never restart active work or re-enable a disabled recurring workflow to show activity.
6. Persist a checkpoint with task, run or dispatch reference, live owner, release SHA, evidence, and next wake. Resume the original work only after confirming it is not active.

## Bounded parallel planning and dependency holds

Implemented in [`scripts/orca-parallel/plan.py`](../../scripts/orca-parallel/plan.py), documented in [`scripts/orca-parallel/README.md`](../../scripts/orca-parallel/README.md), and covered by 17 tests in `scripts/orca-parallel/test_plan.py`.

- **Input schema** `hstack-orca-wave-v1`: a request (runtime, run, coordinator, `max_concurrent`, priority-ordered lanes) and a separately captured snapshot.
- **Gates.** The snapshot must be no more than 90 seconds old, report `runtime_ready: true`, and have complete task, worker, and worktree coverage. Request and snapshot identities must match. `max_concurrent` must be an integer from 1 to 4.
- **Capacity.** Every non-exited worker occupies a slot, including unknown or starting workers, because they may already be writing.
- **Holds.** A lane is held, with a reason, when it conflicts with occupied work (overlapping writable paths, shared contracts or shared mutable state), when a dependency is not independently verified, when a prior or unknown attempt exists, when the live worktree is stale or unavailable, or when no verified capacity remains.
- **Output** `hstack-orca-wave-plan-v1`: `start_candidates`, `held` (task and reason), an input SHA-256, `concurrency_limit`, `initial_capacity`, `writes_performed: false`, and `dispatches_started: 0`. A plan is not a dispatch, reservation, or permission grant.
- **Canary.** `scripts/orca-parallel/canary.py` runs a synthetic wave: two candidates, two holds, zero dispatches.

## Evidence, verification, and closeout

Implemented in [`scripts/orca-completion/check.py`](../../scripts/orca-completion/check.py), covered by 12 tests in `scripts/orca-completion/test_check.py`.

- A worker's completion message is not acceptance (`docs/hstack-v6.md`, step 4).
- The checker is a read-only finish and recovery preflight for one Git task. It refuses a checkpoint whose task, plan SHA-256, task version, or Git revision is stale, and it treats a dirty worktree as unverified.
- Each acceptance criterion needs its own receipt tied to the revision, plan hash, and owner inside the evidence directory; symlinks outside that directory are refused.
- Actions: `ready_for_manual_closeout` (all criteria verified), `continue_one` (one bounded next action with a round number), `observe` (an active owner exists; do not dispatch a duplicate), and `hold` (cancelled, recorded blocker, deadline reached, round budget exhausted, or no verified progress). Every result reports `writes_performed: false`.
- Closeout is reconciled with the current Orca item version and honors native item, PR, and worker guards (`docs/hstack-v6.md`, step 4).

## Escalation

Implemented in [`scripts/orca-escalation/check.py`](../../scripts/orca-escalation/check.py), covered by 9 tests in `scripts/orca-escalation/test_check.py`. It is a read-only preflight and never changes a task.

| Blocker | Route | Owner notified |
| --- | --- | --- |
| `spend` | `needs-you` | Yes; requires a finite positive maximum amount and a three-letter currency |
| `required-human-step` | `human-handoff` | Yes; requires that the platform needs the person |
| `operational-decision`, `verification` | `in-progress` | No |
| `dependency`, `access` | `waiting` | No |
| `outside-authority` | `internal-escalation` | No |

The checker refuses a stale item version or a closed or unknown item, rejects unrecognized blockers, and links to an existing owner item for the same boundary instead of notifying twice.

## Install, cutover, and recovery

Implemented in [`scripts/install/install-ceo-v6.sh`](../../scripts/install/install-ceo-v6.sh), covered by 10 tests in `scripts/install/test_ceo_v6_install.py`, and documented in [`docs/hstack-v6-cutover.md`](../hstack-v6-cutover.md).

- Actions: `stage`, `activate`, `status`, `rollback`.
- The installer stages a pinned payload for one CEO agent, not the global skills tree, and verifies that the staged manifest matches the selected revision from a clean checkout.
- Activation swaps the managed skill directory; rollback restores only the managed CEO skill to its previous revision and does not reverse existing work.
- The cutover runbook requires a fresh read-only canary from the owning Orca chat, keeps dispatch acceptance distinct from actual startup, and states that a simulation is not evidence of runtime-enforced cross-PR arbitration.

## Skills and documentation

- New skills: [`hstack-v6`](../../skills/hstack-v6/SKILL.md) (CEO startup, triage, parallel dispatch, closeout) and [`orca-bot-roster`](../../skills/orca-bot-roster/SKILL.md). `seo` was also added between v5.3.0 and v6.0.1 (`1d58792`); it is a catalog addition, not part of the operating-model change.
- Every skill's bundled `references/hstack-v5.md` was replaced by `references/hstack-v6.md`, and the role section was renamed "HStack V6 role" (`886cb91`). References are generated and drift-checked by `scripts/quality/generate_skill_references.py` and `scripts/validate-skills.mjs`.
- `docs/hstack-v5.md` and `docs/role-model.md` are retained and marked as historical or legacy context.
- `scripts/validate-repo.sh` gained the v6 suites (planner, canary, completion, escalation, installer, and the two pilot fixtures); CI runs it on every pull request (`.github/workflows/validate-skills.yml`).

## Compatibility

- **Unchanged:** the Agent Skills format (`skills/<name>/SKILL.md`), installation with `npx skills add EnzoVezzaro/hstack`, public slash commands, the model-tier map and `## hstack models` block, the multi-repo `<project>` rule, and owner approval for outward actions.
- **Backend:** Orca is the only supported live backend for the v6 workflow. Skills remain usable in other agents that read the format, but the v6 dispatch, roster, and closeout steps assume Orca.
- **Rollback:** V5 documentation is the historical reference; the managed CEO skill can be rolled back with `install-ceo-v6.sh rollback`.

## Limits and unsupported claims

v6.0.1 does **not** claim:

- a runtime-neutral actor fleet (still an RFC: [`docs/proposals/hstack-v6-runtime-agnostic-actors.md`](../proposals/hstack-v6-runtime-agnostic-actors.md));
- automatic Orca schedule activation, or connector authority;
- runtime-enforced cross-PR arbitration (the canary is synthetic);
- any performance, cost, or quality improvement over V5. A separate, isolated v5/v6 benchmark is in progress outside this PR; no result from it is reported here.

The planner, completion, and escalation scripts are preflights. They do not start agents, close items, send messages, or write files; the coordinator must prove those facts in Orca.

Proposal material shipped in the same release commit (`docs/proposals/`, `docs/rfc-v6-organization-engine.md`, `docs/v6-composable-workflows-rfc.md`, the design and Git-integration pilots) describes possible future work. The two pilots have validation fixtures that run in `scripts/validate-repo.sh`, but they are not active instructions in a v6 install.

## Validation observed for this document

On the PR #28 branch, `bash scripts/validate-repo.sh` exited 0 locally on 2026-12-10, including the v6 suites: planner 17 tests, completion 12, escalation 9, installer 10, and the synthetic canary (`candidates: t2, t3`, `dispatches_executed: 0`). This confirms the tracked checks pass. It does not show live Orca behavior or performance.

## Source-to-claim map

| Claim | Source path(s) | Provenance |
| --- | --- | --- |
| v6.0.1 is the implemented, published release | `VERSION`; tag `v6.0.1` | `886cb91` (VERSION), tag on `fcd13c5` |
| V5 roles, principles and historical status | `docs/hstack-v5.md`, `docs/role-model.md` | `v5.3.0`; history note added in `886cb91` |
| HSTACK is policy, Orca is system of record and executor | `docs/hstack-v6.md`, `docs/hstack-v6-cutover.md` | `886cb91`; cutover install section `f678a55` |
| Five operating layers and dispatch rules | `docs/hstack-v6.md` | `886cb91` |
| CEO workflow steps and canary | `skills/hstack-v6/SKILL.md` | `886cb91`, `f678a55` |
| Roster reporting rules | `skills/orca-bot-roster/SKILL.md` | `886cb91` |
| Wave planner gates, cap 1–4, holds, read-only output | `scripts/orca-parallel/plan.py`, `scripts/orca-parallel/README.md`, `scripts/orca-parallel/test_plan.py` | `886cb91` |
| Synthetic canary | `scripts/orca-parallel/canary.py` | `f678a55` |
| Completion actions and evidence checks | `scripts/orca-completion/check.py`, `scripts/orca-completion/test_check.py` | `8d2fad0` (#25) |
| Escalation routes and owner notification | `scripts/orca-escalation/check.py`, `scripts/orca-escalation/test_check.py` | `8d56852` (#22) |
| Scoped install, status and rollback | `scripts/install/install-ceo-v6.sh`, `scripts/install/test_ceo_v6_install.py`, `docs/hstack-v6-cutover.md` | `f678a55` |
| Per-skill references moved to V6 | `skills/*/references/hstack-v6.md`, `scripts/quality/generate_skill_references.py` | `886cb91` |
| Model-routing rule retained | `docs/model-routing.md` | `886cb91` |
| Skill count 62 → 65 | `git ls-tree -d v5.3.0 skills/`, `git ls-tree -d fcd13c5 skills/` | `v5.3.0`, `fcd13c5` |
| Deterministic checks in CI | `scripts/validate-repo.sh`, `.github/workflows/validate-skills.yml` | v6 suites added across `8d56852`, `8d2fad0`, `886cb91`, `f678a55` |
| Unsupported claims | `docs/hstack-v6-cutover.md` ("What is supported"), `README.md` ("What's new in v6.0.1") | `886cb91` |

## Related

- [HSTACK v6 operating model](../hstack-v6.md) and [architecture and cutover runbook](../hstack-v6-cutover.md)
- [HSTACK v6 bot architecture](../hstack-v6-bots.md): the owner's own crew, from GiPiTi to the Orca bots (a description of one setup, not part of v6.0.1)
- [Historical V5 reference](../hstack-v5.md)
- [v5-to-v6 promotion notes](hstack-v6-promotion.md) and unposted [channel drafts](../social/v6-launch-drafts.md)

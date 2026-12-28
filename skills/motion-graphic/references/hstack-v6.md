<!-- Generated from docs/hstack-v6.md by scripts/quality/generate_skill_references.py; do not edit. -->

# HSTACK v6 operating model

HSTACK is the workflow policy. Orca is the system of record and the executor for the supported live backend. A Dot can receive owner requests, prepare evidence, and report results. It is not a second worker scheduler. The workflow remains multi-repo: name the exact project, runtime, worktree and accountable owner.

| Layer | Responsibility |
| --- | --- |
| 1 · Owner interface | Resolve scope, budget and authorizations. A Dot or desktop assistant can submit a scoped handoff and report verified outcomes. |
| 2 · Orca coordinator | Read a current, fully paged inventory. Maintain the run, task and dispatch records; use native events and existing waits rather than double polling. |
| 3 · CEO / directors | Decide deliverables, make normal operational decisions, assign each eligible independent lane in the same wave and record proof of startup. A coordinator ledger tracks children but is not a barrier for them. |
| 4 · Workers / independent reviewers | Change only the owned worktree or resource. Return evidence against the exact revision or artifact, not a verbal Done. Use configured models only inside approved cost and action limits. |
| 5 · Browser and desktop | Use a verified session, suitable connector, or local environment only for the authorized task. A missing session is a dependency, not proof that the owner must intervene. |

## Project routes

- Use `video-lab` for video research, tutorial-derived skills, production, editing and verification. Use `motion-graphic` for a focused coded animation or explainer and `skill-workbench` for reusable non-video workflows.
- Use `game-art` for game sprites, animation, props, tiles and maps. Check the asset contract and verify changes in the target game before accepting them.
- Use `blizzard-game-design-documents` for one-page visual specifications, approved design decisions and actual playtest acceptance. It is an independent adaptation of Stone Librande’s public method.
- Use `game-impostors` for multi-view impostor baking, rendering and matched performance/visual benchmarks; preserve near mesh and gameplay fallbacks.
- Use `game-distribution` for game marketing and distribution. Marketing Tin prepares listing assets, Distribution tracks approved platform submissions and actual acceptance, and the Director owns release QA and changes.
- Use `recalibrate` for a one-time five-hour check of Claude and Codex that reassigns approved work, with an optional priority side. Use `token-balancer` for recommendations without changes.

## Dispatch and completion

When `<project>` selects `session-5h-recent`, follow [five-hour model routing](./model-routing.md#five-hour-routing-for-claude-code-and-codex). Refresh usage before dispatch and at every worker report. Protect the review reserve and honor both the shared cap and the coordinator limit below.

1. Read live project, worktree, item, run and worker state. Separate records labeled active from an actual observed worker. Missing or truncated inventory fails closed.
2. Make each lane declare its owner, worktree/access scope, dependencies and acceptance proof. Prefer ready unrelated lanes over tickets waiting on a shared external gate. Allow at most four concurrent starts per coordinator by default, including work already running. Serialize overlapping writable paths, shared contracts or shared mutable external state, even across branches.
3. Only the owning authorized Orca coordinator dispatches. Use the current version-specific Orca guide. A run is a durable inbox and namespace, not a scheduler; creating a task doesn't start it. Start independent ready work in one wave. Match each start receipt to the correct task and observe actual startup. If delivery is ambiguous, read back first and use only the original supported replay token; do not make a fresh start or duplicate model session.
4. A worker's completion message is not acceptance. Check the exact revision, assay or public result independently. Reconcile the closeout with the current Orca item version; honor native item, PR and worker guards. Route an ordinary remaining decision to the named agent, an actual external wait to a concrete wake, spending to the owner before commitment, and a personal platform step only to the authorized person.
5. Persist a checkpoint with task, run/dispatch reference, live owner, release SHA, evidence and next wake. Resume the original work once only after checking that it is not active. Preserve the previous installed version, and stop rollout if authority, scope, or identity cannot be established.

See the full [architecture and cutover runbook](https://github.com/EnzoVezzaro/hstack/blob/main/docs/hstack-v6-cutover.md). [V5 is historical and a rollback reference](https://github.com/EnzoVezzaro/hstack/blob/main/docs/hstack-v5.md), not an active instruction set in a V6 install.

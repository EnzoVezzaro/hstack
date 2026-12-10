# HSTACK v6: architecture and Orca cutover

## What is supported

The v6 release makes these the default for the Orca backend: portfolio roster, dependency-aware planning, versioned status routing, verified completion, and an explicit worker recovery path. It does not implement a runtime-neutral actor fleet, auto-enable Orca schedules, grant authority to a connector, or claim a performance win over v5. Those boundaries matter: the v6 runtime-neutral actors document remains an [RFC](proposals/hstack-v6-runtime-agnostic-actors.md), and the isolated v5/v6 benchmark needs separate comparable live evidence. A guarded plan is not a running workflow.

| Component | Role | What it must not do |
| --- | --- | --- |
| OpenAI Dot | Owner interaction, verified receipts, scoped scheduling when available | Start a duplicate Orca run; infer its own permission from a draft or assume desktop availability |
| HSTACK policy | Normalize and validate work decisions, plan nonconflicting waves, verify completion and route escalation | Write through a guessed API or impersonate a bot |
| Orca live coordinator | Own items, runs, tasks, workers, sends/replays and actual resource lifetime | Start a lane just because it has a task or count an idle/exited terminal as a start |
| Independent acceptor | Verify output on the exact artifact and adapter | Accept an author's claim or stale test result as independent evidence |

## Native Orca handoff

Run `orca status --json` and load the installed `orca skills get orchestration` guidance. Refuse writes on the wrong host or owning chat. Fully page the task and worker inventories; preserve already active work. Before any model launch, check scope, model availability and spending authority. Use a maximum of four concurrent starts by default, allowing existing workers to occupy slots. Batch explicitly disjoint native starts, collect each result, and record task/dispatch plus startup outcome. Do not interpolate untrusted command text. An ambiguous response is not permission to retry with a new request; check the same original dispatch ID and replay token first. Follow the runtime's item version and scoped ownership for state writes. Do not use a manual automation-run command as a way around its precheck.

For a continued workflow, wait on Orca's existing wake mechanism where possible. If an independent check is scheduled outside Orca, it reads and reports only; it does not launch again. Write an acceptance receipt with version/revision, artifact hash as appropriate, and independent checks. If any required signal is absent, leave the item open with one responsible owner and a named next action. Zero owner pings for ordinary operational decisions; only spend needs an approval, besides steps that an external service specifically requires the person to perform.

## Release and local CEO activation

1. Reconcile the integration branch with current main in an isolated worktree. Never rewrite the existing tag. Run the entire deterministic suite; require GitHub `skill-contract` on the candidate. Check published tag and commit on GitHub after release.
2. Stage the pinned v6 payload for one bot, not the entire global skills tree. Preserve prior HSTACK assets, other bot skills, prompts, awake sessions, identity, credentials, and handoffs. Use the local installer only from the pinned source. No global profile or paid adapter changes.
3. Activate for the existing CEO after the release is public and verify the release revision and selected skill. Validate from its real owning Orca chat with a fresh read-only canary. The canary should show the exact v6 release, compare a blocked task against two disjoint synthetic lanes, and verify duplicate starts are held by the planner. Do not change work items, terminate live workers, or start jobs just to measure this canary.
4. To prove actual parallel execution, record native start receipts for independently authorized disjoint work and keep the actual startup stage distinct from mere dispatch acceptance. A simulation or read-only canary is not evidence that the installed runtime automatically enforces cross-PR arbitration.
5. Roll back just the managed CEO skill to its previous revision if the canary fails or fails to start; do not reverse existing work.

For an authorized existing CEO bot, from a clean checkout at the published revision:

```bash
revision=$(git rev-parse HEAD)
ceo_home=/absolute/path/to/existing/ceo-agent
scripts/install/install-ceo-v6.sh stage --ceo-home "$ceo_home" --revision "$revision"
scripts/install/install-ceo-v6.sh activate --ceo-home "$ceo_home" --revision "$revision" --tag v6.0.1
scripts/install/install-ceo-v6.sh status --ceo-home "$ceo_home"
# Roll back the managed skill only if the post-activation verification fails:
# scripts/install/install-ceo-v6.sh rollback --ceo-home "$ceo_home"
```

The visible bot skill must be a real directory (see [the installed Orca release's scanner](https://github.com/stablyai/orca/blob/v1.4.294/src/main/bots/bot-own-skills.ts#L111-L126)). Do not copy past the managed installation boundary or modify an already running turn. In a fresh CEO turn, use `python3 -B runtime/orca-parallel/canary.py` from the installed skill. This canary is synthetic: two candidates, two holds, zero dispatches. Verify live runtime state separately.

## Primary sources and limits

- [Orca orchestration CLI](https://orca.dev/docs/cli/orchestration) and [Orca's maintained orchestration guide](https://github.com/stablyai/orca/blob/main/skill-guides/orchestration.md): lifecycle, per-task dispatches, native evidence and version-matched CLI capabilities.
- [Orca bots](https://orca.dev/docs/bots), [skills](https://orca.dev/docs/cli/skills), and [automations](https://orca.dev/docs/cli/automations): owning chat, native skills, scopes, and scheduled vs. manual behavior.
- OpenAI [Meet dots](https://learn.chatgpt.com/docs/dots), [Tasks and memory](https://learn.chatgpt.com/docs/dots/tasks-and-memory), and [Controls](https://learn.chatgpt.com/docs/dots/controls): user-facing coordination, scoped wakes, distinct execution location, permission review and result delivery. These sources describe documented behavior, not a Dot-to-Orca API or private implementation.
- OpenAI [Agents API architecture](https://developers.openai.com/api/docs/guides/agents-api/architecture) and [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents): separate coordinator, harness and workspace; bounded collaboration and inherited permissions. Neither is claimed as a new HSTACK runtime adapter.

## Install task-closure policy in existing bot profiles

The stable release installer verifies and owns the pinned CEO skill directory.
Keep that immutable. To apply a reviewed closure-policy overlay before a stable
pack includes it, select existing bot folders from the live Orca roster, then
run the dedicated profile installer. It updates only its marked block in
`SOUL.md`, keeps other instructions and file permissions, and does not create
bots, change models, run workers, or enable automations.

```bash
python3 -B scripts/install/install-task-closure.py --bots-root "$HOME/.orca/bots" --bot ceo-agent --bot director
python3 -B scripts/install/install-task-closure.py --bots-root "$HOME/.orca/bots" --bot ceo-agent --bot director --check
```

In a fresh turn, confirm the owning bot can state the closure rule. Verify the
native watch separately through scheduled-run evidence. Remove just the marked
block to roll back this overlay; do not roll back the pinned skill or unrelated
profile content.

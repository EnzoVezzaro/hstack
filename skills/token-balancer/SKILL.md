---
name: token-balancer
description: "Use when the user asks /token-balancer, wants to know which subscription has allowance left in Orca, or needs a model picked for the next task by remaining quota and past performance, once or on a schedule."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer1,layer2"
---

# Token balancer

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill. Resolve the actual projects, check live state, preserve unrelated work, and keep observed numbers separate from assumptions.

## Purpose

Keep work moving across the owner's Orca projects. Read how much of each subscription is left, then match each next task to a model that has the allowance to finish it and a record of doing that kind of work well. This skill observes and recommends. It never selects an account, launches or reassigns an agent, changes a model, or spends paid credits. To apply the result once on demand, use [recalibrate](../recalibrate/SKILL.md).

**Example:** `/token-balancer <project-a> <project-b>`: what can each project's next task run on right now?
**Example:** `/token-balancer every 2h until Friday, <project>`: the same check on a schedule.

## HStack V6 role

Layer 2 (Orca) supplies live usage, accounts, worktrees, and agent state. Layer 1 turns it into a recommendation for the owner or the project's director to apply. See [hstack-v6.md](references/hstack-v6.md).

**Model tier:** T0 collects and formats the snapshot; use T1 when evidence conflicts or several projects compete for the same allowance. See [model-routing.md](references/model-routing.md).

## Prerequisites

- The Orca CLI on PATH. Confirm with `orca --help`; read `orca skills get orca-cli` when it is available.
- The project set, taken from the request or an explicit `## token-balancer` block in a consumer project's `AGENTS.md`. If neither is clear, ask. The open repo is not the whole portfolio.
- Each project's `## hstack models` mapping, if it has one. It says which models the owner allows per tier.

## 1. Read the allowance

Run the read-only snapshot:

```bash
python3 scripts/token-balancer/snapshot.py          # table
python3 scripts/token-balancer/snapshot.py --json   # for a report
```

Run it from an H Stack checkout. The snapshot reads `result.rateLimits` from `orca account list --json`. Each reported provider (claude, codex, opencode-go, cursor, antigravity, gemini, kimi, minimax, zcode, grok, …) can include `status`, `planType`, and windows such as `session`, `weekly`, `monthly`, or `buckets`, each with `usedPercent` and a reset time.

For Claude and Codex use only `session` for headroom. Weekly values are warnings. Other providers retain their tightest window. For the two-subscription policy read the confirmed cap and reserve. Keep a local JSON reading per unchanged account pair. Example from the H Stack checkout with a 15% reserve:

```bash
readings=$(mktemp -d)
python3 scripts/token-balancer/snapshot.py --json > "$readings/first.json"
# At a worker report 15–60 minutes later
python3 scripts/token-balancer/snapshot.py --previous "$readings/first.json" --reserve 15 --json > "$readings/second.json"
```

Refresh before dispatch and at every worker report without polling. Keep distinct private readings outside version control. Pass the most recent eligible baseline 15–60 minutes old per account pair, retaining earlier readings when reports arrive closer together. Compare samples with the same reset and nondecreasing usage. Discard history on account changes. A reading older than ten minutes, a missing observation time or expired reset is unknown. A missing reset permits provisional use only. Allow one minute of reset clock skew beyond five hours. Never extrapolate an early window average. Without two comparable speeds, use current session use provisionally among eligible providers. A tie keeps the split. The `balance` decision overrides display bands. Skip unknown and hold (actual reserve reached). Favor a side without projected pressure over `slow`. Among sides with the same pressure status, use `expiring` capacity for short tasks within ten minutes of reset, then compare projected use or current use. If both are slow, reduce concurrency even on a tie. If both are out, record the next reset wake or obtain a fresh reading. See the [worked example](references/model-routing.md#five-hour-routing-for-claude-code-and-codex).

- **OpenCode Go is subscription headroom.** Its `status`, `headroom`, `band`, and `error_class` describe only the `opencode-go` rate-limit entry. A missing Go subscription is `status: error`, `headroom: null`, `band: unknown`, `error_class: no_go_subscription`; it does not mean free OpenCode models are unavailable.
- **OpenCode worker/model availability is a separate section.** The JSON snapshot has `opencode.agents` and `opencode.models`. Agent state comes from `orca agent installed --json`: `available` means Orca currently detects that agent CLI as launchable on the selected host; `unavailable` means it is absent from that successful list; `unknown` means the command failed or returned unusable data. This does not launch an agent or verify a task run.
- Model state comes from the read-only `opencode models` catalog. `available` means the exact model ID is listed, `unavailable` means it is absent from a successful nonempty catalog response, and `unknown` means the catalog command failed, timed out, or returned no model entries. In particular, check `opencode/hy4-flash-free`. Catalog presence is not quota, remaining usage, successful authentication, or proof that a run will complete.
- `opencode.recent_run_failure` is based on `orca search "Free usage limit reached" --agent opencode2 --sort newest --json`. It exposes only a match count and a sanitized evidence label, never session identifiers, titles, or message text. `observed` proves that a specific indexed run matched the phrase; it does not establish current model availability or a numeric quota. `not_observed` means the bounded search returned no match, not that no failure exists. `unknown` means search evidence was unavailable.
- Never turn plan names, model labels, missing subscriptions, or error strings into quota percentages. In particular, a “Free usage limit reached” response is a run-level failure signal, not proof that all OpenCode models are unavailable.
- Do not copy emails, account ids, credential sources, auth sources, or home paths into a report. The snapshot emits only allowlisted fields and sanitized error classes.

## 2. Gather performance evidence

For each project, look at recent work of the same kind (bug fix, tests, UI, refactor, review):

- `orca worktree ps --json` and `orca worktree list --repo <project> --json` for active and finished worktrees, and the agent and model that ran each one where Orca records it.
- Verified outcomes: merged PRs, green CI, and passed acceptance checks count. "Agent said done" without a check does not.
- Failure signals: verification failed twice, the work was reassigned, or a higher tier had to escalate.
- The project's `## hstack models` notes and any earlier token-balancer reports.

Compare like with like. Session percent, weekly percent, requests, and tokens are different units, so don't rank them against each other. When there are fewer than three comparable outcomes, mark the recommendation **provisional**.

## 3. Recommend

For each `<project>`, take the next task and its tier from [model-routing.md](references/model-routing.md), then choose in this order:

1. Allowed for that tier by the project's `## hstack models` mapping.
2. For the two-subscription policy apply `balance.next` among capable models, respecting the shared strong-worker cap and different-model review. Recommend giving the healthier available side the next eligible task. Never offer paid fallback. Keep nearly finished work in place. Follow the checkpoint and reserve rules in model routing. For other providers `ready` means at least 40% left and `tight` means 15% to below 40% (small tasks only). Skip `hold` and `unknown`.
3. Use the best verified record on comparable work to resolve remaining choices.
4. Prefer lower cost among equivalent choices.

Give a different-provider fallback only if eligible. If nothing qualifies, say so and give the earliest reset time. Don't push the task up a tier just to find capacity. Raising the tier is the owner's call.

When several projects draw on the same provider, split by priority. The highest-priority project gets the scarce allowance first, and the rest move to the fallback.

## Periodic review

For a schedule, use [horizon](../horizon/SKILL.md) to draft a fresh-run monitor with an owner-chosen cadence and end date. The prompt names the project set, the snapshot command, the report destination, and the no-reassignment rule. Activate it only after the owner confirms cadence, end date, prompt, and scheduler. Each run re-reads live values instead of carrying old balances forward. It reports only changes that matter: a provider changed band, a reset happened, or a recommendation changed.

## Report

Include recent pace, projected balance, reserve and the least urgent task to pause if needed. One line per provider: band, headroom, binding window, reset, and observation time. Then for each `<project>`: next task and tier, recommended model and fallback, the evidence behind it, confidence (observed / provisional), and any owner action needed. End with the next scheduled check, only if one is actually active.

## Limitations

- Orca only reports providers it can read. A provider showing `unavailable` might still have quota left. Report it as unknown.
- Usage is per account, not per project. Projects that share an account share its allowance.
- A snapshot goes stale. Reset times are exact, but usage keeps moving while agents run.

## Troubleshooting

- **No `rateLimits` in the output:** this Orca version doesn't report usage. Report unknown and withhold subscription routing.
- **A provider error:** report the sanitized error class. Do not reproduce raw provider error strings, which may include account or authentication details. Fixing account configuration is an owner action.
- **OpenCode catalog or agent probe is unknown:** report the source and safe error class (`timeout`, `command_failed`, `command_unavailable`, `invalid_json`, or `invalid_response`). Do not substitute old chat history for current model availability.
- **The numbers look wrong:** check `updatedAt`, re-run after a minute, and report both readings rather than picking one.

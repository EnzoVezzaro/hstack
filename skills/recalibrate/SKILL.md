---
name: recalibrate
description: "Use when the user types /recalibrate, optionally with claude or codex as the priority, to check how much five-hour allowance both have left and reassign new work, reviews and running work accordingly."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer2"
---

# Recalibrate

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## Purpose

Read Claude and Codex usage now, then rebalance the work once. [token-balancer](../token-balancer/SKILL.md) owns the readings and the comparison and only recommends. This command adds the run-out time and an optional priority, and applies the result.

**Example:** `/recalibrate`: balance both sides across the live `<project>` work.
**Example:** `/recalibrate claude`: new work and independent reviews go to separate Claude instances first, with Codex as fallback.

## HStack V6 role

Layer 2 (Orca) supplies usage and live owners. The coordinator that owns the run applies the plan. See [hstack-v6.md](references/hstack-v6.md).

**Model tier:** T0 reads and formats; T1 decides what is least urgent when priorities conflict. See [model-routing.md](references/model-routing.md).

## Prerequisites

- An H Stack checkout for the helper script and a live Orca CLI. Confirm with `orca --help`.
- The reserve and strong-worker cap from the consumer project's `## hstack models` block, if set. The default reserve is 15%.

## 1. Read both sides

```bash
python3 scripts/token-balancer/recalibrate.py                      # balance both
python3 scripts/token-balancer/recalibrate.py claude --reserve 15  # Claude first
```

For each side it prints what is left of the five-hour window, the pace, when it runs out and when it resets. Then it names the side for new work, the side for reviews, and the side to relieve. Decide by this window, never by weekly use.

Pace needs a reading 15 to 60 minutes old. The script keeps recent readings in a private local file, without account names, and matches them to the same account and reset. Without one it shows a **window average** once an hour has passed. An average is a warning, not a reason to pause work; run again in 15 minutes.

## 2. Find what is running

List live workers with `orca worktree ps --json` and `orca orchestration worker-list --json`, following every page. For each one on Claude or Codex note `<project>`, task, author, urgency, and whether it is mid-change or nearly done. Ignore finished sessions. If the inventory is incomplete, report the numbers and move nothing.

## 3. Reassign

Typing `/recalibrate` authorizes routing, pausing and moving tasks that are already approved, within their existing limits. It does not authorize a push, merge, new scope or spending. If this session does not own a run, hand its coordinator the plan and mark it **unsent** or **proposed** until confirmed.

1. **New work** goes to the named side. A priority side keeps it even when it is expected to run out early; pass on the warning, and do not move its running work away while it still takes new work. At the reserve or without a fresh reading, use the fallback.
2. **Reviews** always go to a separate instance, never the author. With a priority they go to that side, and may use its reserve. Without one they go to the opposite side from the author. If only one side has allowance and no priority was named, work written on that side needs a different included model there, capable of the review. If there is none, the review waits for the opposite side. A second instance of the same model is not enough.
3. **Relieve** only a side the script lists under `Pause`. Choose its least urgent task: nothing waits on it, it has no deadline, and it is not nearly done. Ask its worker to stop at the next clean commit that its task already allows. Never interrupt or stop it mid-change.
4. **Move** a paused task only after its worker confirms the commit and that it stopped. Hand over project, task, SHA, checks and next step, then start it once on the named side. With no target, leave it paused and record the reset as its wake.
5. Respect the worker cap. Keep nearly finished work where it is.

Use included allowance only. Never enable overages, buy credits, redeem a reset credit, or switch accounts. If both sides are out, wait for the earliest reset.

## Report

Keep it to a few lines:

- Claude and Codex: percent left, pace, run-out time, reset time.
- New work and reviews: side, and fallback.
- Paused: task, project and commit, or "nothing".
- Moved: task, from and to, or "nothing".
- Warnings, including a priority side that will run out before its reset.

Say which changes were confirmed and which were only requested.

## Limitations

- Usage belongs to the account, not to one project, and keeps moving while agents run. Run-out times are estimates.
- This runs once. For a check at every worker report or on a schedule, use [token-balancer](../token-balancer/SKILL.md).

## Troubleshooting

- **A side is `unknown`:** its reading is missing, expired or over ten minutes old. Give it no new work, and do not guess a number.
- **The service refuses work despite a balance:** treat that side as unavailable and report it.
- **A worker does not confirm its commit:** leave the task with it. Do not start a second copy.

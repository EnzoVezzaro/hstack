---
name: horizon
description: "Use when work must keep running for days or weeks on a schedule: writes a self-contained run prompt, cadence, end date, and progress log, then sets up the schedule after the user confirms."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer1"
---

# Horizon: long tasks on a schedule

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

For work that outlives one session: a monitor, a crew review, a weekly report, a slow migration. Different from `plan-horizon`, which only writes a plan.

## HStack V6 role

Layer 1 (assistant) designs the schedule with the owner; Layer 2 (Orca) or Codex runs it; each run does one bounded step on a worker.

**Model tier:** runs at T0 or T1; use T2 for material findings, persistent stalls, or a configured review gate. See [model-routing.md](references/model-routing.md).

1. Agree four things with the user: the goal, the done condition, the cadence, and the end date. No end date, no schedule.
2. Break the goal into run-sized steps with `break-it-down` if it is not already one repeatable step.
3. Write the run prompt so a fresh agent with no memory can act on it:
   - the one project or repo it works on, and what it must not touch or mix in;
   - where to find the current checkpoint (for example `.hstack/horizon/<id>.md`); reuse it and append new evidence, owner and next action when they change;
   - one bounded step per run;
   - "stay quiet when nothing material changed";
   - no pushing, merging, publishing, deploying, buying, or deleting without the owner;
   - the report format for a run that does have news.
4. Choose the scheduler that is available:
   - **Codex automation** (default): `kind = "heartbeat"`, the prompt, an RFC 5545 `rrule` with `UNTIL` for the end date, and a target thread. Create it through Codex so it is bound to a thread; if you write `~/.codex/automations/<id>/automation.toml` directly, leave `status = "PAUSED"`.
   - **Claude Code**: `/schedule` for cloud runs, or `/loop` while a session stays open.
   - **Orca**: an Orca automation through `orca-cli`.
5. Show the user the prompt, cadence, end date, and scheduler. If the request already asked you to set it up, that authorization is already supplied: activate that exact schedule without asking again. Otherwise activate only after they confirm.

## Report

Schedule id, scheduler, cadence, end date, the run prompt, and where the progress log lives.

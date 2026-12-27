<!-- Generated from docs/model-routing.md by scripts/quality/generate_skill_references.py; do not edit. -->

# Model routing: escalate and downgrade

HStack runs on one rule retained in V6: **expensive intelligence makes decisions, cheap intelligence does the work.** This page turns that rule into something every skill follows: which tier starts a task, when it moves up, and when it moves back down.

Your own map lives in your `AGENTS.md` (or `CLAUDE.md`) under a `## hstack models` heading. Run [`/setup-hstack`](https://github.com/EnzoVezzaro/hstack/blob/main/skills/setup-hstack/SKILL.md) to detect your agents and write it. Without that block, skills use the defaults below.

H Stack coordinates a **multi-repo** setup. Name the target `<project>` for every task, resolve it to the exact Orca repo/worktree, and keep each repo's instructions, model map, quota observations, and worktree state separate. For tasks spanning repos, list each project explicitly. Use [`/token-balancer`](https://github.com/EnzoVezzaro/hstack/blob/main/skills/token-balancer/SKILL.md) for read-only, evidence-based quota and model recommendations across a named project set.

## Five-hour routing for Claude Code and Codex

Select `window: session-5h-recent` in the consumer project's `## hstack models`. Confirm the review and fix reserve (example `reserve-percent: 15`) and shared cap (example `max-strong-workers: 2`). Use included capacity only. Verify overages are off. Never fall back to paid credits.

1. **Before dispatch and at every worker report**, refresh [the snapshot](https://github.com/EnzoVezzaro/hstack/blob/main/skills/token-balancer/SKILL.md) and active owners. Compare each five-hour balance (100 minus used %), recent burn in percentage points/hour and hours to reset. Weekly use is warning only. Honor service refusals.
2. **Route the next eligible task** to the side with more projected balance at reset (current balance minus burn × hours remaining). Hold ordinary work only at the actual reserve. A projected breach means slow down and favor the healthier peer. If both project a breach, keep the lower projection working at reduced concurrency. On equal pressure prefer a short task on allowance expiring within ten minutes. If pressure persists at the next report, pause its least urgent work at a clean authorized commit. Prefer finishing nearly complete work. A tie keeps the split. With missing speed, compare current balances provisionally after pressure and expiry checks. Missing or stale usage blocks that side.
3. **Protect handoffs.** Record project, task, owner, SHA, checks and next step. Confirm the original worker stopped before resuming once on the eligible peer. If a clean commit is unavailable, preserve edits with their owner. At exhaustion checkpoint and switch safely or record a wake at reset (request fresh data if unknown). Never spend the reserve on ordinary work.
4. **Keep quality fixed.** Use the strongest included model for design, debugging, security and independent review at medium effort unless high risk or failed. Use smaller models only for bounded work with a proving check. Escalate after two failures. Require a different reviewer on the final revision, and a different model unless the owner names a priority side. Only the authorized coordinator dispatches within [V6 limits](./hstack-v6.md) and the shared cap.

**Owner priority.** [`/recalibrate`](https://github.com/EnzoVezzaro/hstack/blob/main/skills/recalibrate/SKILL.md) applies this comparison once, on demand. `/recalibrate claude` or `/recalibrate codex` sends new work and independent reviews to that side first. Reviews still need a separate instance, never the author, and the other side is the fallback. The reserve, clean-commit and no-paid-credits rules still apply, and an early run-out is still reported.

For example, over 30 minutes in `<project>`, Claude rises from 30% to 40% used with three hours left. Its remaining 60% at 20 points/hour projects to zero. Codex rises from 38% to 42% with two hours left, projecting to 42% remaining. With 15% reserved, give Codex the next ready task. Reverse the assignment if the readings swap. These are estimates. Track verified results, retries and escalations per role and window before claiming savings or equivalent quality.

## Tiers

![The model pyramid: you and ChatGPT on top, then high mode, directors (optionally OpenCode Go), supervisors, and workers at the base](https://raw.githubusercontent.com/EnzoVezzaro/hstack/main/assets/animations/tier-pyramid.gif)

| Tier | Name | Anthropic | OpenAI | Others | Use it for |
| --- | --- | --- | --- | --- | --- |
| You | Owner | | | | Approve, decide, own the product. Nothing ships without you |
| ChatGPT | Main coordinator and assistant | | | | Talks to you, plans the day, routes work down |
| **T3** | High mode | Fable | Astra | | Architecture, security, extra high powers, and briefs that failed lower down |
| **T2** | Directors | Opus | GPT Sol | OpenCode Go (optional) | Planning, acceptance criteria, reviews, decisions |
| **T1** | Supervisors | Sonnet | Terra | Capable free OpenCode models (preferred for routine supervision); OpenCode Go (optional, paid) | Debugging, multi-file changes, checking the workers |
| **T0** | Workers | Haiku | Luna | OpenCode Go or free models | Routine execution: tests, docs, cleanup, setup, data gathering, first drafts |

OpenCode Go can be assigned at any tier: director, supervisor or worker. Pick the cheapest capable tier; a paid model is not required just because it is Go. For routine supervision, prefer a capable free OpenCode model and check availability live; Freebuff free models are an option when that account is active, but it is currently suspended for this user. Use paid supervision only when the task needs it. These are the defaults. `/setup-hstack` detects which of them you actually have and writes your own map.

### Any provider fits the same shape

The tiers describe jobs, not brands. GLM (Z.ai), DeepSeek, Kimi, or any other provider works the same way: the provider's strongest model goes in high mode, its flagship in directors, a mid-size model in supervisors, and its fast or flash model in workers. Mixing providers is fine. When independent review is required, use a separate reviewer; a different model can add useful diversity but does not substitute for independence.

### The zero-dollar version

![The zero-dollar pyramid: only OpenCode and Freebuff, with you as high mode](https://raw.githubusercontent.com/EnzoVezzaro/hstack/main/assets/animations/tier-pyramid-free.gif)

| Tier | Name | Models | Notes |
| --- | --- | --- | --- |
| **T3** | High mode | You | For the times you need extra high powers, the call stays with you |
| **T2** | Directors | Freebuff: DeepSeek V4 Pro, Kimi K2.7 Code; OpenCode: strong free model | Freebuff full mode only |
| **T1** | Supervisors | Capable free OpenCode models (prefer); Freebuff: MiMo 2.5 Pro, MiniMax M3 | Freebuff full mode only; that account is currently suspended for this user |
| **T0** | Workers | Freebuff: DeepSeek V4 Flash, MiMo 2.5; OpenCode free models (`big-pickle`, `space-bunny-free`) | Also in Freebuff's limited mode |

For routine supervision prefer a capable free OpenCode model; Freebuff free models are an option only when that account is active. Check availability live and use paid supervision only when the task needs it.

Know the limits before you go free:

- Free models come and go, and rate limits tend to hit in the middle of a task.
- Freebuff runs on ads, and full mode is only available in some countries.
- Limited mode gets DeepSeek V4 Flash and MiMo 2.5, and six one-hour sessions a day.
- Some free models are labeled "Collects data for training". Read the label before you paste code.
- Accounts can be suspended without warning. Mine is, right now; see the note in the README.

Freebuff's model names follow its README, and versions move fast (this machine already had `mimo-v2.6-pro` configured).

## Start low

Start every task at the lowest tier that can do it. Most HStack skills start with the workers (T0) or supervisors (T1); each skill states its starting tier in its **HStack V6 role** section.

## Escalate one tier when

1. The same brief fails verification twice at the current tier.
2. The task touches architecture, security, money, deleting data, or a product decision.
3. The worker reports low confidence, or two workers return conflicting results.
4. The context the task needs is larger than the current model handles well.

Escalate one tier at a time. Say in the report why you escalated.

## Downgrade when

1. A higher tier has written the plan or the acceptance check. Execution goes back to T0 or T1 with that brief.
2. The task turned out to be routine.
3. The free model you wanted is down or rate-limited. Try the next free model before a paid one.

## Always

- The worker can run routine acceptance checks. For required independent review, use someone other than the author; use a different model when the task or workflow calls for it. Orca closeout still requires its native independent evidence.
- Paid tiers (T2, T3) are spent on decisions and reviews, not on typing.
- Show the worker the real limits it needs to plan around, when known. Never exceed an approved budget; stop at the boundary and retain the evidence and next step.
- Escalating never skips the owner's approval for outward-facing actions.

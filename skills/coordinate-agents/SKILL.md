---
name: coordinate-agents
description: "Use when the user asks to supervise, dispatch, or check work done by several agents. Finds live agents with relay-room, assigns bounded tasks, and verifies results against evidence."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer2"
---

# Coordinate agents

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## HStack V6 role

Layer 2 (Orca) routes the tasks; Layer 3 decides what to dispatch and accepts results. See [hstack-v6.md](references/hstack-v6.md).

**Model tier:** T2 dispatches and accepts; workers start at T0 and move up only by the escalation rules. See [model-routing.md](references/model-routing.md).

1. Find the live Orca projects, owners, and agents with `relay-room`.
2. Keep one owner for a single lane. Give each genuinely independent or specialized task a bounded scope, context, and acceptance check.
3. Do not assign the same work twice. Check the queue before dispatching.
4. Pick each worker's tier with [model-routing.md](references/model-routing.md): start at T0, move up one tier after two failed verifications or for architecture, security, money, or deletion, and hand execution back down once a higher tier has written the plan. Note every escalation in the report.
5. Use `proagent-equip` if it fills a specific specialist context gap; do not require it before a model change. Use `ace-workspace` only for a new requested crew.
6. Accept an agent's report only when there is evidence: a diff, a passing check, or a visible result. Send unverified reports to `verify-and-fix`.
7. In Orca, use the [v6 CEO workflow](../hstack-v6/SKILL.md) to plan a batch of disjoint work. Start eligible lanes together through their existing authorized owner; a waiting lane never blocks independent work. Keep at most four concurrent starts by default. Read back actual startup, then verify the deliverable before closing.

## Report

A table: project, agent, task, status, evidence, next step. Do not publish or merge; use `publish-git` for that, and only when asked.

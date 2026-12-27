---
name: proagent-equip
description: "Use when the user asks to equip an agent with a professional profile, run proagent. Gives the worker a ProAgents profile so a cheaper model works like a specialist."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer3"
---

# Equip a worker with ProAgents

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## Purpose

Uses [ProAgents](https://github.com/EnzoVezzaro/proagents), which gives an existing coding agent a profession: expertise, methods, rules, tools, and verification practices.

## HStack V6 role

Layer 3 picks the profile; Layer 4 runs equipped at T0 or T1. Use a profile to fill a named expertise or context gap; do not stack profiles or change model tiers by default.

**Model tier:** T2 picks the profile; the equipped worker runs at T0 or T1. See [model-routing.md](references/model-routing.md).

1. Install if missing: `npm install -g @reposell/proagent`.
2. Run `proagent detect` to see which harness is present, and `proagent list` for available profiles.
3. Pick the profile that matches the task, for example `security-engineer`, `staff-engineer`, or `developer-experience-engineer`. Combine two when needed: `proagent equip staff-engineer security-engineer`.
4. Check it with `proagent inspect <profile>` and `proagent validate`.
5. Equip the worker: `proagent equip <profile>`, or `proagent compile <profile> --target claude-code` for a specific harness.
6. Dispatch within the existing ownership scope. Keep an independent verifier when warranted or required.

## Report

Profile used, harness, validation result, and the worker it was given to.

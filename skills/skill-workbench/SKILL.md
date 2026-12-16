---
name: skill-workbench
description: "Skill design from observed repeatable work. Use when the owner says /skill-workbench, asks to create a skill, encode a repeated task."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer1"
---

# Skill workbench — evidence to reusable procedure

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## Purpose

Skill design from observed repeatable work.

## HStack V6 role

Layer 1 (assistant) turns a repeated, evidenced task into a skill; Layer 3 reviews it. See [hstack-v6.md](references/hstack-v6.md).

**Model tier:** T2 drafts the skill; T0 checks the examples. See [model-routing.md](references/model-routing.md).

Optional upstream references (use only when installed): `skill-creator`.

## Collect evidence first

- Search local session history in a stated time window for repeated examples. Inventory installed skills in global and project-local folders; deduplicate copies and ignore vendored dependency trees.
- Distinguish **invocation** (a recorded tool call), **exact-name mention** (the name appears in text, a brief, or a file path), and **inference** (behavior matches a trigger without either). Record which kind supports each conclusion.
- Capture user corrections, tool order, repo instructions, inputs, outputs, failure modes, and stop conditions. Mark gaps instead of filling them with invented policy.

## Decide whether a workflow is warranted

- Prefer a small skill for a stable task with a recognizable trigger and a repeatable output.
- If evidence is sparse or conflicting, say so and draft only the supported core. Do not turn one unusual incident into a universal rule.
- State the skill's name, scope, dependencies, and source skills, including when another installed skill is required.

## Write it

- Follow the installed `skill-creator` guidance and standard `SKILL.md` frontmatter; put the trigger in the description and keep the body procedural.
- Keep preservation, authority, and observable acceptance as invariants. Link optional methods instead of scripting every step. Audit inherited rules against their original failure modes before making them permanent.
- Link to source skills and evidence notes in H Stack. Do not copy unrelated proprietary or vendored skill bodies.

## Report confidence

State the window searched, what appears repeated, and what remains inference. Counts of mentions or copied files are not counts of successful invocations.

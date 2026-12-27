---
name: verify-and-fix
description: "Use when the user reports a broken behavior or asks to verify that a change works. Reproduces the issue, fixes the cause, and reruns the same path."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer4"
---

# Verify and fix

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## HStack V6 role

Layer 4 supervisor reproduces, fixes, and verifies; Layer 3 reviews anything large. See [hstack-v6.md](references/hstack-v6.md).

**Model tier:** T1 reproduces and fixes. Escalate to T2 after two failed fixes. Use an independent reviewer when policy, risk, or the user requires one. See [model-routing.md](references/model-routing.md).

1. Reproduce the reported behavior exactly as described. If you cannot reproduce it, report what you tried and stop.
2. Find the cause, not the symptom. Fix it at that point.
3. Rerun the path that failed against the fixed revision. Add the relevant suite where effects extend beyond that path or repo policy requires it.
4. Use `patch-patrol` when independent review is required; assess behavior and risk, not line count.
5. If the fix may have caused a regression, compare with the last known-good version using `save-point`.

## Report

Reproduction steps, root cause, the fix, and the before and after results.

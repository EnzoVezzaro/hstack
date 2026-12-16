---
name: implement-feature
description: "Use when the user asks to build or change a feature. Writes the acceptance check first, implements the smallest change, then hands verification to verify-and-fix."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer4"
---

# Implement a feature

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## HStack V6 role

Layer 4 owns implementation and evidence. Layer 3 handles architecture, material risk, and acceptance decisions that need its judgment. Routine work uses the lowest capable approved tier. See [hstack-v6.md](references/hstack-v6.md).

**Model tier:** T0 for routine changes, T1 for multi-file work. Escalate to T2 after two failed verifications or when the change crosses an architecture boundary. See [model-routing.md](references/model-routing.md).

0. Use `acc-context` only if the repo has ACC and it supplies missing context for the affected area.
1. Confirm the repo, branch or worktree, and any uncommitted changes. Do not overwrite work in progress.
2. Write the acceptance check first: a test, or an observable behavior you can run. Ask if ambiguity changes the scope or acceptance; otherwise state a reversible assumption.
3. Implement the smallest change that passes the check. Keep unrelated edits out.
4. Run the acceptance check on the finished change. Add relevant regression checks for broader impact or repository requirements.
5. Use `verify-and-fix` if a check fails or a separate verification pass is needed. Keep required independent review and commit authorization unchanged.

## Report

Changed files, the acceptance check and its result, and what is not done yet.

---
name: horizon-loop-test
description: "Use when the user types /horizon-loop-test or wants tests driven to a goal over many iterations: every test green."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer4"
---

# Horizon loop for tests

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## Purpose

A `horizon-loop` where the metric is the test suite.

## HStack V6 role

Layer 4 workers fix failures; Layer 3 decides when a failing test is wrong rather than the code.

**Model tier:** T0 for straightforward failures, T1 for anything spanning several files. After two failed fixes of the same test, escalate one tier. See [model-routing.md](references/model-routing.md).

1. Agree the goal: all green, coverage at or above a number, or N clean consecutive runs to rule out flakes.
2. Run the full suite and record the baseline in the loop log.
3. Each iteration: isolate the first distinct failure, fix its cause, and rerun the failing test. Run the full suite when needed to find remaining failures, check broad changes, or count an agreed consecutive clean run, and before declaring the goal met.
4. Never skip, delete, loosen, or mark a test optional to make it pass. If the test itself is wrong, stop and ask a T2 reviewer or the owner.
5. For flakes, rerun the suite the agreed number of times. A flake counts as a failure until its cause is fixed.
6. Stop on the goal, on the iteration limit, or after three iterations with no progress.

## Report

Baseline and final results, tests fixed with their causes, tests still failing, and any test flagged as wrong.

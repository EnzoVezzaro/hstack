---
name: get-stoned
description: "Use when the user types /get-stoned or asks to think outside the box: new ideas for a product, feature, or problem."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer4"
---

# Get stoned: divergent thinking

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## Purpose

Structured idea generation. Go wide first, judge later, and keep the strange ideas long enough to see whether one of them is the good one.

## HStack V6 role

One worker can generate and compare ideas. Use parallel workers only if distinct perspectives justify it.

**Model tier:** generate at the lowest capable tier; use another model or T2 judgment only when it adds value. See [model-routing.md](references/model-routing.md).

1. State the problem in one sentence and the constraint that matters most (time, money, users, tech). If the user gave a solution instead of a problem, ask what problem it solves.
2. List the assumptions everyone is making about the problem. Flip each one and ask what would follow.
3. Pick the lenses most likely to produce distinct useful ideas:
   - **borrow:** how would another field solve this (games, logistics, biology, finance, music)?
   - **extremes:** what if it had to work with no budget, or with unlimited budget, or in one day?
   - **remove:** what if the main feature did not exist?
   - **invert:** how would you make the problem worse, and what is the opposite of that?
   - **random input:** pick an unrelated object or word and force a connection.
4. Keep every idea in the list at first, including the absurd ones. Do not judge while generating.
5. Compare promising ideas on impact, effort, and novelty. Mark the ones that could be tested in a day.
6. Pick two or three: one safe, one bold, and one strange one that still scored well. For each, describe the smallest prototype or experiment that would prove it.
7. Make no code changes. Hand the chosen ideas to `break-it-down` or `implement-feature` if the user wants to build one.

## Report

The problem, the assumptions that changed, and the two or three picks with their first experiment.

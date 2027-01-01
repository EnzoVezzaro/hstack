---
name: research-explain
description: "Use when the user asks to research a library, repository, or market, or asks why a component works the way it does."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer4"
---

# Research and explain

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## HStack V6 role

Layer 4 gathers evidence; Layer 3 decides on the recommendation. See [hstack-v6.md](references/hstack-v6.md).

**Model tier:** T0 gathers sources; T2 makes the recommendation. See [model-routing.md](references/model-routing.md).

1. State the question in one sentence.
2. Start with the most relevant primary source. Use GitHub search when repository evidence is needed; compare candidates on fit, activity, license and maintenance only when choosing among them.
3. Read the source, not only the README, for anything you recommend.
4. Explain the mechanism. Separate what is verified from what is inferred.
5. Make a recommendation with the main unknowns.

## Public company and role research

Start with official company pages, job postings and published team or press contacts. If those sources do not answer a specific business question, an existing authorized Monid connection can help discover candidate organizations and professional roles. Read [the optional Monid workflow](references/monid-people.md) before making any call. It is a discovery aid, not an identity authority, screening service, or permission to contact people. No connection or spending is enabled by this skill.

## Report

Question, candidates compared, recommendation, evidence with links, and unknowns. Make no code changes.

---
name: ui-design
description: "Use when the user asks to design or adjust a UI, landing page, styles, or logo. Inspects the real screen at desktop and phone widths before and after changes."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer3"
---

# Design UI and landing

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## HStack V6 role

Layer 3 sets the direction; Layer 4 implements; Layer 5 checks the real screen. See [hstack-v6.md](references/hstack-v6.md).

**Model tier:** T2 sets direction; T0 or T1 implements. See [model-routing.md](references/model-routing.md).

1. Inspect the actual screen at desktop and phone widths with `interface-check`.
2. Use the project's existing tokens and components. Do not invent new ones.
3. Check contrast, focus states, and responsive layout.
4. Make logos or images only when asked.
5. Apply the `antislop-ui` rules, then confirm the result with a fresh screenshot.

## Optional experiment mode

Use [Design lab](references/design-lab.md) when the user asks for inspiration or an experimental interaction to prototype, not for a routine UI fix. Keep one isolated prototype and compare it to an explicit baseline using the same inputs. Use the existing visual test to check the result; do not promote work or change Orca routing from this mode.

## Report

Before and after screenshots, the issues found, what was changed, and what still looks off.

# HSTACK v6.1.0

HSTACK v6.1.0 builds on the Orca-backed operating model first released in v6.0.1. It adds a scoped task-closure installer, expands the bot-roster procedure, and includes an opt-in visual design lab.

## Added

- A task-closure and recovery policy installer for explicitly named, existing bot profiles. The installer validates targets, maintains a managed policy block, and supports read-only checks. See [`install-task-closure.py`](../../scripts/install/install-task-closure.py), the [policy](../../skills/hstack-v6/references/task-closure.md), and the [cutover guide](../hstack-v6-cutover.md).
- An expanded [`orca-bot-roster` skill](../../skills/orca-bot-roster/SKILL.md) for live bot, assignment, session, and worktree snapshots; evidence-based status classification; and duplicate-work guards.
- An opt-in [UI design lab](../experiments/design-lab/README.md) that compares one reference against a frozen baseline and fixture before handing behavior checks to `visual-test`.
- A [v5-to-v6 reference](hstack-v5-to-v6-comprehensive.md), owner-specific bot-architecture page, and revised visual promotion materials.

## Compatibility and limits

- The supported live backend remains Orca. The design lab is optional and does not change the runtime or scheduler.
- The task-closure installer is explicit and scoped to named, existing profiles; it does not run as part of release publication.
- This release makes no v5-to-v6 benchmark-improvement claim. The paired benchmark pilot remains separate and requires observed results.
- Runtime-neutral actors and automatic dispatch remain unsupported claims.

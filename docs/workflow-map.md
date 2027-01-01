# Workflow map

H Stack groups the recurring work into five shelves. The map separates behavior visible in the local monthly activity analysis from new compositions, and names the evidence tier for each. It does not claim that an H Stack route name was historically invoked.

## Work shelves

| Shelf | Work seen in the activity record | H Stack routes | Evidence status |
| --- | --- | --- | --- |
| Build and coordinate | Existing Orca teams, bounded worker tasks, integration, review, and skill authoring | HSTACK (`/hstack`), Orca Bot Roster, Take One Dude, Relay Room, Patch Patrol, Skill Workbench | `orchestration` and `orca-cli` were invoked; coordination and review are inferred from that activity. Authoring is inferred from one observed authoring session. All H Stack route names are thread-only. |
| Experience and recovery | Visual reviews, responsive and accessibility checks, regression recovery | Interface Check, Save Point | Visual-review sources (`impeccable`, `antislop-ui`, `orca-computer-use`) were invoked; Save Point is inferred from repeated user corrections. Both route names are thread-only. |
| Daily operations | Morning briefings, day/week/month planning, end-of-day reports, blockers | A New Day, Plan Horizon, Wrap Day, Blocker Radar | User-specified routines over live Orca state; no historic invocation was found. |
| Video Lab | Video-learning and production tasks requested by the owner | Video Lab, Motion Graphics | Proposed route composition from separately discovered skills and an observed tutorial transcript; no historical Video Lab invocation or render run claimed. |
| Marketing & distribution | Owner-requested game distribution inventory and listing workflows | Game Distribution, Product Hunt Launch | New game-specific composition; no historical skill invocation or live publication claimed. |

## Routing rules

- **Orca Bot Roster** reconciles ownership and live evidence. **HSTACK v6** plans independent CEO lanes and verifies closeout through the Orca adapter. The [task closure contract](../skills/hstack-v6/references/task-closure.md) governs inactive or stalled work. Installation alone does not turn on a scheduler.

- H Stack serves work across multiple repositories. Identify the `<project>` or explicitly list all projects before routing; never assume the currently open repo is the target.
- For a code change, start at **HSTACK (`/hstack`)**. It routes to project coordination, interface work, regression recovery, independent review, or skill authoring.
- For a scoped gameplay design question use **[Blizzard-style Game Design Documents](../skills/blizzard-game-design-documents/SKILL.md)**: a new, independent, source-attributed one-page visual design and review composition, not historical invocation or live game proof.
- For distant 3D geometry and foliage optimization use **[Game Impostors](../skills/game-impostors/SKILL.md)**: source-attributed atlas and LOD experimentation, not historical invocation or measured game proof.
- For game-specific sprites, animation, maps and prop art, use **Game Art**: a proposed, project-first workflow with optional Agent Sprite Forge and actual game validation, not historical invocation evidence.
- For game marketing and publication, use **[Game Distribution](../skills/game-distribution/SKILL.md)**: a new owner-requested composition of platform research, actual release QA, listing stages and evidence. It is not historical invocation or proof of live integration.
- **Take One Dude** is a new composition for a single agent to own one named project outcome, choose a bounded execution path, and report concrete probe evidence; it is not a historic skill invocation.
- For a repeated non-video task, use **Skill Workbench**. It builds a skill from recorded evidence rather than assumed preferences.
- For video learning, video-to-skill, reference analysis, original video production and verification, use **[Video Lab](../skills/video-lab/SKILL.md)**. Select only the needed specialists from its [toolbox](../skills/video-lab/references/toolbox.md); learning alone is not execution or permission to install. Motion Graphics remains a focused companion.
- **Benchmark** is a new composition for measuring skill quality, harness loading, and routing in fresh environments; it is not a historic skill invocation and does not claim live task success on its own.
- **Resume All** is a new composition over Orca's portfolio state; it resumes only genuinely interrupted work and is not a historic skill invocation.
- **Recalibrate** is a new command requested by the owner. It applies the Token Balancer comparison once, on demand; it is not a historic skill invocation.
- For personal daily operations, choose the smallest fit: **A New Day**, **Plan Horizon**, **Wrap Day**, or **Blocker Radar**.

## Evidence boundary

The source report covers 2026-10-21 through 2026-11-21. It searched local Claude Code transcripts and a partial Orca bridge audit; it did not cover every harness, machine, account, or session store. See [skill-usage.md](skill-usage.md) for counts and limitations. H Stack's composition names are not presented as prior usage.

Three compositions drafted in the earlier revision — `field-notes`, `launch-runway`, and `portfolio-radio` — are not part of this inventory. They had no invoked, mentioned, or inferred evidence tier and were proposed only as new names over recurring activity; they were removed rather than kept to reach a skill count. `field-notes` and `portfolio-radio` were also explicitly rejected.

- For public company and role research, the optional [Monid reference](../skills/research-explain/references/monid-people.md) extends the existing research workflow. This is a new reference, not evidence of an installed or previously used connector.

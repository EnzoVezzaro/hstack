# HSTACK v6 bot architecture

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="../assets/h-stack-banner.png">
    <img src="../assets/h-stack-loop.gif" alt="H Stack banner: camo blocks with code, notes, a brain, and game panels connected by a pulsing gold path" width="90%">
  </picture>
</p>

This is my crew as it runs today: from GiPiTi, the main agent coordinator I talk to, down to the bots that live in Orca. It describes my own setup, not something HSTACK installs. Bot names and runtimes come from `orca bot list --json` (11 bots, read 2026-12-10); each bot's routing comes from its own instructions. Live state is always in Orca, not in this page.

```mermaid
flowchart TD
  Owner(["Owner<br/>approves spend, posts, merges, releases"])
  GiPiTi["GiPiTi<br/>main agent coordinator<br/>Codex today"]
  Owner <--> GiPiTi

  subgraph Orca["Orca · system of record and executor"]
    CEO["CEO Agent · Codex<br/>runs the hstack-v6 skill<br/>priorities, dispatch, closeout"]

    subgraph Leads["Leadership"]
      CTO["CTO<br/>engineering, security"]
      CFO["CFO<br/>revenue, costs"]
    end

    subgraph Growth["Growth specialists"]
      SEO["SEO<br/>Especialist"]
      Tin["Marketing<br/>Tin"]
      Dist["Distribution"]
      Social["Social Media<br/>Specialist"]
      Jobs["Job Hunting &amp;<br/>Income Specialist"]
    end

    subgraph Side["Independent bots"]
      Marley["Bot Marley · Codex<br/>bounded experiments"]
      Watcher["Subscription Balance Watcher<br/>alerts every bot on low quota"]
    end

    Director["Director<br/>one chat per project<br/>scope, acceptance, verification"]
    Crew["Supervisors T1 and workers T0<br/>created per task, removed after"]
  end

  GiPiTi <-- "scoped requests in, verified results out" --> CEO
  CEO --> Leads
  CEO --> Growth
  CEO --> Side
  CEO --> Director
  Leads -- "bounded briefs" --> Director
  Growth -- "site and tracking briefs" --> Director
  Director <-- "task brief, evidence on the revision" --> Crew
```

## Who does what

| Bot | Runtime in Orca | Job | Hands work to |
| --- | --- | --- | --- |
| GiPiTi (outside Orca) | Codex | My main coordinator. Takes my requests, gathers evidence, relays scoped work into Orca and reports back. It is not a second scheduler. | CEO Agent |
| CEO Agent | Codex | Portfolio priorities, dispatch and closeout with the [`hstack-v6`](../skills/hstack-v6/SKILL.md) skill. Also answers me directly as the owner-facing assistant. | Every bot below |
| CTO | OpenCode | Engineering, architecture, infrastructure, security. | Director |
| CFO | OpenCode | Revenue, costs, deals, a daily results brief. | Director |
| Director | OpenCode | One persistent chat per project: scope, acceptance, verification. Creates and removes supervisors and workers for each task. | Supervisors and workers |
| SEO Especialist | OpenCode | Technical SEO, keywords, rankings. | Director |
| Marketing Tin | OpenCode | Promotion copy and assets, AdSense, staged posts. | Director, CFO |
| Distribution | OpenCode | Launches, listings, referrals, the distribution calendar; use [game-distribution](../skills/game-distribution/SKILL.md) for named game projects. | Director |
| Social Media Specialist | OpenCode | The daily social pass, replies and staged posts. | Director, CFO, Job Hunting & Income Specialist |
| Job Hunting & Income Specialist | OpenCode | Job and income opportunities. | Director (daily report), CTO, CFO, Social Media Specialist |
| Bot Marley | Codex | Bounded experiments and divergent research with the stoner-family skills ([`get-stoned`](../skills/get-stoned/SKILL.md), [`stoner`](../skills/stoner/SKILL.md), [`haf`](../skills/haf/SKILL.md)). Reports PASS, FAIL or INCONCLUSIVE with evidence. | Director, when an experiment needs project work |
| Subscription Balance Watcher | OpenCode | Watches provider balances with the [`token-balancer`](../skills/token-balancer/SKILL.md) snapshot and alerts every bot when one runs low. Does nothing else. | All bots (alerts only) |

## Rules the diagram follows

- **One dispatcher.** Only the owning Orca coordinator starts work ([HSTACK v6](hstack-v6.md), step 3). GiPiTi hands requests in, but it doesn't start workers.
- **Supervisors and workers are not bots.** The Director creates them for each task and removes them afterwards. They return evidence against the exact revision.
- **Specialists don't edit projects directly.** Site, code and tracking changes go to that project's Director as a bounded brief.
- **I still approve the outward steps.** Spending, posts, merges, deploys and releases wait for my yes.
- **Runtimes change.** "Codex" and "OpenCode" are what each bot runs on as of 2026-12-10. Check `orca bot list` before relying on them.

See also: [HSTACK v6 operating model](hstack-v6.md), [architecture and cutover runbook](hstack-v6-cutover.md), [v5-to-v6 change reference](releases/hstack-v5-to-v6-comprehensive.md).

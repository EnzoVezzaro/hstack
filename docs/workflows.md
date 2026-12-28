# Workflows

For the active operating model, see [HSTACK v6](hstack-v6.md).

For the current [v6.1.0 release notes](releases/hstack-v6.1.0.md), see the release file. The [v5-to-v6 change reference](releases/hstack-v5-to-v6-comprehensive.md) records the original v6.0.1 transition; its [promotion summary](releases/hstack-v6-promotion.md) and [unposted channel drafts](social/v6-launch-drafts.md) are historical review materials.

Twelve core workflows from the activity analysis of Claude Code, Codex, OpenCode, and Freebuff prompts, plus the commands added for work the analysis did not cover. Counts and flows are approximate; they come from keyword classification. The W1–W12 labels are historical taxonomy, not active instructions inside skills.

## Core workflows

| Skill | Command | Workflow |
|---|---|---|
| `implement-feature` | `/implement-feature` | W1 Implementar funcionalidad |
| `verify-and-fix` | `/verify-and-fix` | W2 Verificar y arreglar |
| `orca-bot-roster` | `/orca-bot-roster` | Live ownership, work status and next action |
| `hstack-v6` | `/hstack-v6` | Parallel CEO work waves and verified closeout |
| `coordinate-agents` | `/coordinate-agents` | W3 Coordinar agentes |
| `research-explain` | `/research-explain` | W4 Investigar y explicar |
| `publish-git` | `/publish-git` | W5 Publicar y git |
| `run-local` | `/run-local` | W6 Correr y probar en local |
| `docs-content` | `/docs-content` | W7 Contenido, productos y docs |
| `setup-install` | `/setup-install` | W8 Instalar y configurar |
| `cleanup-refactor` | `/cleanup-refactor` | W9 Limpieza y refactor |
| `ui-design` | `/ui-design` | W10 Diseño UI / landing |
| `security-backend` | `/security-backend` | W11 Seguridad, datos y backend |
| `hstack` | `/hstack` | W12 Otros / general (entry point and router) |

## Added commands

| Skill | Command | Extends |
|---|---|---|
| `a-new-day` | `/a-new-day` | Daily operations |
| `blocker-radar` | `/any-blockers` | Daily operations |
| `plan-horizon` | `/plan-day`, `/plan-week`, `/plan-month` | Daily operations |
| `wrap-day` | `/wrap-day` | Daily operations |
| `relay-room` | `/relay-room` | W3 Coordinar agentes |
| `patch-patrol` | `/patch-patrol` | W2 Verificar y arreglar |
| `interface-check` | `/interface-check` | W2 Verificar y arreglar |
| `save-point` | `/save-point` | W2 Verificar y arreglar |
| `skill-workbench` | `/skill-workbench` | W12 Otros / general |
| `video-lab` | `/video-lab` | Video learning, tutorial-to-skill, visual breakdown, style, production and verification |
| `visual-test` | `/visual-test` | W2 Verificar y arreglar |
| `product-hunt-launch` | `/product-hunt-launch` | W7 Contenido, productos y docs |
| `set-analytics` | `/set-analytics` | W11 Seguridad, datos y backend |
| `fix-ci` | `/fix-ci` | W5 Publicar y git |
| `deploy` | `/deploy` | W5 Publicar y git |
| `antislop-review` | `/antislop-review` | W10 Diseño UI / landing |
| `game-art` | `/game-art <project>` | Game artwork, sprite/animation QA and actual engine integration |
| `blizzard-game-design-documents` | `/blizzard-game-design-documents <project>` | Visual one-page game design, mechanics, review and playtest evidence |
| `game-impostors` | `/game-impostors <project>` | Multi-view impostors, geometry LOD and matched graphics performance verification |
| `game-distribution` | `/game-distribution <project> [audit\|prepare\|submit\|verify\|monitor]` | Game marketing, platform ranking, release listings, submission evidence and verified distribution |
| `motion-graphic` | `/motion-graphic` | W10 Diseño UI / landing |
| `seo-audit` | `/seo-audit` | W7 Contenido, productos y docs |
| `seo` | `/seo` | W7 Contenido, productos y docs |
| `humanize` | `/humanize` | W7 Contenido, productos y docs |
| `write-readme-opensource` | `/write-readme-opensource` | W7 Contenido, productos y docs |
| `cleanup-worktrees-branches` | `/cleanup-worktrees-branches` | W5 Publicar y git |
| `cleanup-disk-space` | `/cleanup-disk-space` | W9 Limpieza y refactor |
| `reconcile-branches` | `/reconcile-branches` | W5 Publicar y git |
| `cleanup-orca` | `/cleanup-orca` | W9 Limpieza y refactor |
| `cleanup-chats` | `/cleanup-chats` | W9 Limpieza y refactor |
| `resume-work` | `/resume-work` | W3 Coordinar agentes |
| `handoff` | `/handoff` | W3 Coordinar agentes |
| `stoner` | `/stoner` | Long-horizon loops (W3 + W2 + W5) |
| `break-it-down` | `/break-it-down` | W3 Coordinar agentes |
| `horizon` | `/horizon` | Long-horizon scheduling |
| `horizon-loop` | `/horizon-loop` | Long-horizon loops |
| `horizon-loop-test` | `/horizon-loop-test` | W2 Verificar y arreglar |
| `horizon-loop-ego-lite` | `/horizon-loop-ego-lite` | W2 Verificar y arreglar |
| `release` | `/release` | W5 Publicar y git |
| `check-github` | `/check-github` | W4 Investigar y explicar |
| `420` | `/420` | W6 Correr y probar en local (session start) |
| `let-me-watch` | `/let-me-watch` | W6 Correr y probar en local |
| `get-stoned` | `/get-stoned` | W4 Investigar y explicar |
| `haf` | `/haf` | W10 Diseño UI / landing |
| `puff-puff-pass` | `/puff-puff-pass` | W1 Implementar funcionalidad |
| `pineapple-express` | `/pineapple-express` | W3 Coordinar agentes |
| `setup-hstack` | `/setup-hstack` | Model routing |
| `acc-context` | `/acc-context` | W4 Investigar y explicar |
| `protect-repo` | `/protect-repo` | W5 Publicar y git |
| `reposell-release` | `/reposell-release` | W5 Publicar y git |
| `proagent-equip` | `/proagent-equip` | W3 Coordinar agentes |
| `ace-workspace` | `/ace-workspace` | W3 Coordinar agentes |
| `token-balancer` | `/token-balancer` | Model routing and recurring quota review |
| `recalibrate` | `/recalibrate [claude\|codex]` | On-demand five-hour check and reassignment, with an optional priority |
| `take-one-dude` | `/take-one-dude <project>` | Fast task ownership with a measured finish and concrete probes |
| `benchmark` | `/benchmark` | Skill quality, harness loading and routing checks; see [benchmark.md](benchmark.md) |
| `resume-all` | `/resume-all` | Portfolio-wide Orca resume with same-capability model mapping |
| `orca-bot-roster` | `/orca-bot-roster` | Bot-by-bot roster, live assignment classification and verified next action |

## Routing: canonical procedures and small overrides

The router [`/hstack`](../skills/hstack/SKILL.md) classifies work and names one skill. It is a front door, not a step inside every workflow; skills do not route back to it mid-task. Public slash commands stay unchanged.

| Job family | Canonical procedure | Explicit override |
|---|---|---|
| Build a feature | `implement-feature`: acceptance check first, smallest change, then `verify-and-fix` | `take-one-dude` adds one owner and concrete finish probes but uses the same build/verify procedure. `puff-puff-pass` adds a tier rule: cheap builder, different stronger reviewer. Neither invents a second build method |
| Something is broken | `verify-and-fix`: reproduce root cause, fix, rerun the exact path | `save-point` when the contract is "it worked in an older version"; `fix-ci` when the failing check is CI |
| Review a change | `patch-patrol` for an independent diff review | `antislop-review` for generic writing/style patterns; `interface-check` for screen layout and accessibility; `visual-test` for real browser or desktop flows. These inspect different artifacts and do not replace each other |
| Change or design UI | `ui-design` for design work; `interface-check` for a screen-level pass; `visual-test` for real interaction | `haf` is inspiration research only. For a requested experiment, use the optional `ui-design` lab to compare a prototype against a baseline; `visual-test` verifies it |
| Learn from a video, compile a skill, or make/review a video | `video-lab` (select learn, skill, breakdown, style, make/edit or verify) | Existing Video Skill, visual-analysis and rendering companions; `motion-graphic` remains focused. No duplicated extractor or renderer |
| Coordinate agents | `relay-room` for one live Orca project; `coordinate-agents` for several workers | `stoner` is a standing long-horizon loop over many repos, not a one-off coordination call |
| Ship | `publish-git` prepares and commits; `deploy`, `release`, `product-hunt-launch`, and `game-distribution` handle their named targets | Authorization is scoped per action; see the shared [execution contract](skill-contract.md) |

Handoffs are one-way: a skill may hand verification to `verify-and-fix`, review to `patch-patrol`, or preparation to `publish-git`, and then stops owning that step. Avoid chains that hand a task back to the skill that produced it; that is circular routing and unbounded recursive handoff.

## Authorization

Readiness is a technical gate, never an authority grant. `commit` ends at a local commit; `push`, PR, `merge`, `deploy`, `release`, and deletion each need their own scope of authorization. A standing rule in the consumer project's `AGENTS.md` (for example `stoner`'s scoped PR-branch push) is authorization already supplied and must not be asked for again. See [skill-contract.md](skill-contract.md#5-authority-and-safety-gates).

## Make them yours

These are starting points. Put personal settings, such as which agents to coordinate or which deploy targets exist, in `CLAUDE.md` or `AGENTS.md`, so you can update the skills without losing them.

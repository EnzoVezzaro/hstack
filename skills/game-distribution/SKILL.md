---
name: game-distribution
description: "Use when a game needs distribution, store or web portal submissions, AI-game discovery, release listings, platform-specific publishing, or player acquisition and monetization checks."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer3,marketing,gaming,distribution"
---

# Game distribution

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Other H Stack skills are **optional companions**, not installed with this skill. The [platform catalogue](references/platforms.md) is the starting point, not an evergreen approval list. Use the [distribution ledger](references/release-ledger.md) for each consumer project.

## HSTACK V6 role

Marketing Tin prepares honest copy, cover art, trailer and audience hypotheses. Distribution owns the listing calendar and per-platform ledger; the Director owns game changes and release readiness, CFO reviews costs and commercial terms. The owner approves each outward action and spending. Use only the actual configured roles; never claim a bot, connector or session was used without observing it.

**Model tier:** T0 researches and drafts, T1 verifies packaging and platform fit, T2 reviews rights/exclusivity, publication scope and release acceptance. Use the consumer project's configured models; do not purchase access.

## Mode and scope

`/game-distribution <project> [audit|prepare|submit|verify|monitor] [platforms] [revision]`

- `audit` (default): read current project, existing release and actual platform inventory; rank routes by fit, reach evidence, fee, technical requirements and rights. No changes.
- `prepare`: create local submission package, metadata, localized copy, screenshots, platform adapter proposal and ledger. No upload, publish or account change.
- `submit`: after the owner authorizes the named release and destinations, use the official upload/submit route or existing authorized MCP/API; no implied authority for fees, new credentials, contracts or broader rights. Check existing records and receipts first. Keep editorial review and public launch distinct.
- `verify`: open the actual listing from a player perspective, launch the game and observe first playable interaction on the named revision; report only confirmed status. Fixes require their own authorized scope.
- `monitor`: check a submitted listing for approval, rejection, changes and measurable player/revenue metrics using existing permitted access; persist a bounded next check and stop condition. Never resubmit to force a result.

## Workflow

1. Resolve the named game, repo, current exact release SHA/tag and build output; inspect README, license, asset/model provenance, tested hardware and existing public URLs. Record engine, HTML5/WebGL/WebGPU/native targets, available controls, size and loading constraints, age/content rating, online services, language, saves, analytics and music rights. If AI assists creation or operates at runtime, disclose it accurately per current platform rules; do not imply model provenance you cannot verify. Use `game-art` for asset QA and `visual-test` / `verify-and-fix` for actual runtime readiness.
2. Open the official submission documentation from [platforms.md](references/platforms.md) and refresh current fees, acceptance and AI rules. Classify independent-build uploads/hosting, AI-specific directories, curated portals, aggregators, native stores and engine-specific creator ecosystems separately. Rank **free-to-submit, established channels first**, then verified zero-upfront-cost emerging AI-native communities (Patch.gg, AIGameShare, Mable). Paid, unknown-cost and engine-bound routes are excluded from the zero-budget queue. Rank by project-fit and measured reach; publisher network reach is potential audience, not per-game players. Check overlapping partner routes and contract conflicts before signing: Poki may require web exclusivity, Newgrounds prohibits prompt-generated games. Never treat publishing with one partner as proof the game is live on all its partners.
3. Prepare a canonical playable release, self-contained or platform-adapted build, exact checksum, localized listing, controls, accurate AI disclosure, screenshots from real gameplay, accessible cover, short trailer where appropriate and privacy/rights metadata. Check cold load to first playable movement (not splash screen), input, audio, saves, mobile/desktop performance, memory, size, broken links and SDK lifecycle. Respect the platform's sandbox, permitted analytics, ad rules and file limits. Test each adapter separately; no static mock as a gameplay proof.
4. Choose a first wave: owned canonical URL, itch.io, Playgama Sandbox, Patch.gg (confirm repository/source/history and author metadata visibility, AI training setting and source-review policy before any push; default-open and existing public GitHub are not consent), AIGameShare, Mable, relevant AI creator/discovery communities; then curated CrazyGames/Y8 and other aggregators after quality and rights checks; native stores or engine-specific ecosystems only with compatible builds. Stage every listing with truthful assets and explicit approval boundaries. Prefer built-in free routes and already-authorized tools. Use an MCP integration only once official, installed, scoped and authenticated; do not install or grant access merely because a catalogue includes a link. Never leak private prompts or tokens to a page or commit.
5. Submit exactly the approved artifact to the approved platform, with existing authorized access. Record submission ID, timestamp, status and evidence immediately. If uncertain, inspect the existing state before retrying. Separate `submitted` from independently verified `live`; stop on policy rejection, contractual conflict, payment or permissions requiring the owner. Do not publish low-effort clones to inflate volume.
6. Verify listing by playing the approved version, capture actual URL, runtime/device and result. Measure views → starts → first objective, playtime/retention and revenue only from valid permitted data. A vendor's reach statement or a platform's acknowledgment is not a payout, player count or live listing. Maintain the ledger and next check. Recommend one high-value iteration (loading, first-minute experience, listing creative) based on measured failure or funnel evidence.

## Report

Game and exact revision; ranked platform plan with official policy links and last-checked date; artifact/QA evidence; current status per destination; public URLs/receipts only if observed; verified metrics and costs; blockers, next check and remaining owner approvals. Finish read-only/local work without making a public side effect when scope is missing.

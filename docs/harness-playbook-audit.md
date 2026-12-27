# HSTACK v6 harness playbook audit

Scope: all 65 skill entry points at base `7e296f3`, plus the shared contract and model routing. The two shared references are regenerated into every shipped skill. “Retain” means no entry-point change in this PR; the skill still receives the common policy. This is a static policy audit, not evidence of a live model lift.

## Evidence and decisions

- [Anthropic: Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/) measured the cost of several redundant instructions in a toy support-desk harness. HSTACK drops blanket delegation and rechecking, not required independent acceptance or receipts.
- [OpenAI: Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) and [Codex harness engineering](https://openai.com/index/harness-engineering/) favor contextual pointers and executable checks over loading every document or describing every step.
- [OpenAI: ChatGPT prompting guidance](https://help.openai.com/en/articles/10032626-prompt-engineering-best-practices-for-chatgpt) and [OpenCode instructions](https://opencode.ai/docs/instructions/) inform harness-specific examples, not assumptions of equal tools or capabilities.
- The [paired audit worksheet](../skills/benchmark/references/harness-friction-audit.md) links independent papers and defines a controlled follow-up. No live comparisons, vendor prompt-audit runs, or provider-level speedup claims are part of this change.

Apply these decisions only to discretionary process. Maintained boundaries include user approvals, sandbox and tool permissions, limits on spend, live ownership, exact-revision evidence, safe retry and readback, and native Orca review/completion guards. Requested or required independent review stays independent. An explicitly requested reliability streak is the measurement, not duplicate verification.

## Skill-by-skill disposition

| Skill | Disposition | Reason |
| --- | --- | --- |
| `420` | Retain | App and playback order matters to actually start the requested audio. |
| `a-new-day` | Retain | Current state is necessary for an actionable briefing. |
| `acc-context` | Adjust | Inspect focused context or topology only when it answers a gap. |
| `ace-workspace` | Retain | Crew setup is the requested outcome, not incidental delegation. |
| `antislop-review` | Retain | Uses targeted findings and a final check. |
| `benchmark` | Adjust | Add paired harness audit; reserve higher-tier review for consequential or public claims. |
| `blocker-radar` | Retain | Live state distinguishes a real blocker from stale evidence. |
| `break-it-down` | Adjust | Split only useful lanes; shared contracts and resources can block parallelism. |
| `check-github` | Retain | Search commands are options for different targets. Select the relevant surface. |
| `cleanup-chats` | Retain | Inventory and explicit approval protect destructive actions. |
| `cleanup-disk-space` | Retain | Before/after space and scoped removal checks prove the outcome. |
| `cleanup-orca` | Retain | Complete inventories, cleanup previews and just-in-time removal checks protect live work. |
| `cleanup-refactor` | Adjust | Validate coherent batches by risk; verify the final affected behavior. |
| `cleanup-worktrees-branches` | Retain | Cleanliness, merged revision and ownership are distinct safeguards. |
| `coordinate-agents` | Adjust | Delegate distinct work; load a specialist profile only for a real gap. |
| `deploy` | Retain | Preflight checks and live deployment proof answer different questions. |
| `docs-content` | Adjust | Recheck changed or material claims rather than every unchanged fact. |
| `fix-ci` | Adjust | Prefer exact-revision CI evidence; no implicit commit or retry. |
| `get-stoned` | Adjust | Let the useful perspectives decide breadth instead of mandatory model fan-out and quotas. |
| `haf` | Retain | Browsed examples are the requested research, not ritual verification. |
| `handoff` | Adjust | Load ACC only if evidence is missing; keep delivery and ownership receipts. |
| `horizon` | Adjust | Escalate on material signals; update the existing checkpoint rather than recreate it. |
| `horizon-loop` | Retain | Repeated measurement is the requested task and has stop conditions. |
| `horizon-loop-ego-lite` | Adjust | Keep the agreed streak; separate diagnostic reruns from counted runs. |
| `horizon-loop-test` | Adjust | Use narrow tests per fix; keep full runs for coverage, final gates or streaks. |
| `hstack` | Adjust | Load only relevant companions; let one owner implement and verify routine work. |
| `hstack-v6` | Retain | Native single-owner dispatch and independent closeout are runtime guarantees. |
| `humanize` | Retain | Focused copy edit; existing voice and factual checks remain useful. |
| `implement-feature` | Adjust | Focus context and tests; no obligatory second pass after sufficient proof. |
| `interface-check` | Adjust | Load relevant visual guidance and delegate only distinct lanes or required review. |
| `let-me-watch` | Retain | Opening the real running app is the deliverable. |
| `motion-graphic` | Retain | Format and rendered frame checks catch output-specific failures. |
| `orca-bot-roster` | Retain | Complete live inventory and write-boundary checks are load-bearing. |
| `patch-patrol` | Adjust | Keep explicit independent review; add specialist or UI checks for gaps. |
| `pineapple-express` | Retain | Dispositions and owner approvals protect undelivered work. |
| `plan-horizon` | Retain | Explicit horizons separate current evidence from planning. |
| `proagent-equip` | Adjust | Equip for a specific expertise gap; independent verification is conditional. |
| `product-hunt-launch` | Retain | Claim, link and publish-approval checks are material boundaries. |
| `protect-repo` | Retain | License and repository identity checks cannot be inferred. |
| `publish-git` | Adjust | Reuse exact staged evidence and reserve independent review for when required. |
| `puff-puff-pass` | Adjust | Preserve this explicitly independent workflow, but avoid redundant suites and unchanged review passes. |
| `reconcile-branches` | Retain | Per-integration checks are needed to isolate conflicts and combined regressions. |
| `relay-room` | Retain | Live receiver, ownership, receipt and combined proof are separate facts. |
| `release` | Adjust | Reuse exact-release evidence and run stale or missing gates. |
| `reposell-release` | Adjust | Avoid an implicit global install; retain commerce gates. |
| `research-explain` | Adjust | Start at the relevant primary source; compare options when choosing among them. |
| `resume-all` | Retain | Actual ownership, progress and startup checks prevent duplicate launches. |
| `resume-work` | Retain | One verified unfinished step, not a restart of completed work. |
| `run-local` | Retain | HTTP readiness, the main flow and PID ownership are distinct checks. |
| `save-point` | Retain | Replaying a known-good path is essential for regression isolation. |
| `security-backend` | Retain | Scope, secrets and safeguards are not prompt overhead. |
| `seo` | Adjust | Reuse the matching technical audit; keep separate AI search checks. |
| `seo-audit` | Retain | Bounded technical scope and measured evidence are the deliverable. |
| `set-analytics` | Adjust | Confirm receipt once from the provider; avoid implicit proxy and commit. |
| `setup-hstack` | Retain | This is an explicit configuration inventory; keep user confirmation. |
| `setup-install` | Retain | Small dependency, secret and runnable baseline checks. |
| `skill-workbench` | Adjust | Encode durable invariants; keep optional methods and evidence discoverable. |
| `stoner` | Adjust | No default two-model review on every routine comment or unfinished patch. |
| `take-one-dude` | Retain | Already uses one owner, proportionate probes and bounded iteration. |
| `token-balancer` | Retain | Live, time-stamped allowance is a resource signal, not an extra review. |
| `ui-design` | Retain | Responsive before/after checks are meaningful for layout changes. |
| `verify-and-fix` | Adjust | Prove the failed path and scope regression/review by risk. |
| `visual-test` | Adjust | Address actual flakiness and preserve user-owned instances. |
| `wrap-day` | Retain | Cross-project state and remaining ownership are the output. |
| `write-readme-opensource` | Adjust | Reuse valid command evidence; keep the pre-publication leak check. |

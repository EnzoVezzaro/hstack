# Harness friction audit

Use this recipe when maintaining a prompt, skill, or coordinator policy. The experiment is an HSTACK proposal, not a claim that any change already makes HSTACK faster. Do not audit unrelated prompts or lift hard limits or approval gates.

## What the evidence supports

- Chase AI's [video](https://www.youtube.com/watch?v=YqFgQoJkxuE) points to Lance Martin's [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/), an Anthropic engineering playbook, not a paper. On its toy support-desk benchmark, mandatory fact-finding delegation (+55%), per-call model review (+89%) and repeated verification (+23%) increased average cost per ticket in separate tests. Its undersized-budget experiment measured 41% vs 100% resolution on the last five tickets of each shift. These are not coding-task or HSTACK performance estimates.
- OpenAI's [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) and [Codex harness engineering case study](https://openai.com/index/harness-engineering/) favor concise, discoverable project guidance and checks the agent can run. The case study is not a randomized comparison.
- Gloaguen et al., [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988v3), found no general improvement in task success and over 20% higher average inference cost across their settings. Nonstandard project constraints are a separate purpose for these files. Khatri's [Claude Code/Codex ablation](https://arxiv.org/abs/2607.27250) found no measurable correctness change in its own sample, not proof that context never helps.

- For ChatGPT itself, the [OpenAI/Bocconi randomized study](https://cdn.openai.com/pdf/novices-and-llm-august-2026.pdf) tested access to ChatGPT Edu (GPT-4o) and causal-reasoning training across 1,053 undergraduates. It studied a business assignment, not tool-using agents or prompt ablations. Use it as separate evidence about human review and outcome measurement, not as validation of a Codex or HSTACK rule.

## Apply it in each environment

| Environment | Give the agent | Keep outside the prompt |
| --- | --- | --- |
| Claude Code | Goal, context needed for the task, real budget and acceptance test. Treat the vendor prompt audit as optional diagnostic advice, not permission to remove rules. | Permissions and approval gates, reviewer checks where risk warrants them, durable checkpoints. |
| Codex | Short repository pointers, goal, allowed scope and observable finish. Use a Goal for sustained tasks only where the runtime supports it. | Sandbox, scoped write authority and deterministic final checks. |
| ChatGPT | Outcome, audience, constraints, source material and one success check. Ask for evidence specific to the tools actually available. | Do not assume shell, repository access, automatic retries, or configurable token budgets. See [OpenAI's ChatGPT prompting guide](https://help.openai.com/en/articles/10032626-prompt-engineering-best-practices-for-chatgpt). |
| OpenCode | Task-relevant instructions and skills; verify the chosen model and profile before comparing. | Keep its runtime permission rules separate from task prose. See [instructions](https://opencode.ai/docs/instructions/) and [permissions](https://opencode.ai/docs/permissions/). |

## Audit worksheet

1. Name the project, exact policy line, model/harness and version, observed failure the rule prevents, owner, and test. If the rule protects security, privacy, spend, publishing, concurrency, or required independent sign-off, keep the boundary in both arms. Do not remove it because a model got better.
2. Keep A as the current policy. In B change one variable: remove a redundant review, make delegation conditional, replace boilerplate with a pointer, or show an existing budget instead of hiding it. Do not change the budget amount when testing visibility. Prefer one accountable worker for a single lane; use separate workers when the tasks are genuinely independent or the review requires independence.
3. Pin identical code, tools, task inputs, limits, permissions, and completion checks. Use fresh sessions, repeat each case, and alternate arm order. Include a routine change, a dependency failure that should leave evidence and a next step, and a sensitive operation the policy must block. Test each harness/model separately; do not pool results to claim a rule works everywhere.
4. Grade external evidence first: acceptance pass/fail, unexpected mutations, duplicate attempts, or false Done. Then record usage, billed cost when available, wall time, tool calls, handoffs, and retries. Record missing metrics as NOT RUN or unavailable, not zero. Reject any variant that weakens guardrails or acceptance; only propose adopting B where the measured gain holds across repeated trials.
5. Use one relevant final acceptance check rather than automatic review after each low-risk action. Record specific failures and retry only when safe, bounded, and justified by new evidence. For real waits, leave a durable checkpoint and a responsible wake. Do not re-run ambiguous side effects to obtain a receipt.

HSTACK keeps one owner per writable lane and retains native closeout guards and required approvals. This worksheet neither modifies Orca nor runs a vendor audit or paid experiment by itself.

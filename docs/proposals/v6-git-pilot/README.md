# HSTACK v6 Git integration pilot

Keep Git, GitHub and Orca. This PR proposes a five-PR pilot and adds local checks. It does not activate a ruleset, connect a new provider, grant merge permission, or deploy anything.

## Pilot gate

1. Start with HSTACK only. Before enabling a live rule, verify that the actual required check is named `skill-contract`, runs on PRs, comes from GitHub Actions and reports success on the current combined revision. Confirm the owner has an authorized recovery path. The [disabled ruleset example](ruleset.example.json) targets only `main`: require a PR, require passing current-base CI, block ref deletion and non-fast-forward updates. Apply it only as a separately authorized repository settings change. Bind the check to its expected integration when setting it in GitHub. No paid upgrade or visibility change.
2. Give each active PR one named accountable owner and one canonical Orca worktree. Every independent experiment gets a separate, disposable rehearsal checkout, not another owner or a competing PR branch. Record the exact repository, PR number, base SHA, head SHA and Orca workspace ID.
3. Fetch the remote base and PR head. Use native Git to detect conflicts without changing a checkout; rehearse the combined change in a fresh isolated worktree. For a conflict, let GPT-6.2 Sol **or** Opus 5.5 propose the narrowest fix in the isolated checkout. The model does not own merge, release, or deletion authority. Record what each side intended and inspect the file-level diff; neither an automatic pick of one side nor a clean textual merge proves correctness.
4. Run the full `skill-contract` suite and the affected behavior/regression tests on the **combined** result. Record tested base/head and the resulting tree or commit, failing-to-passing evidence when applicable, plus reviewer. If the base or candidate changes, repeat the affected checks; never treat old green checks as valid for a new head.
5. After an authorized merge, verify the actual remote `main` result and record a workspace disposition in the **ordinary handoff**. For exact ancestry use the verified remote tip. For a squash/rebase, require a matching merged PR receipt and manual content review; patch similarity or merge status alone is not removal proof. Do not remove primary, active, unknown or changed worktrees. If retained, state owner, next action and review date. No automatic cleanup.

## Five-PR scorecard

Capture the next five HSTACK PRs after the pilot is activated. Use the same definitions for a baseline sample from the preceding five if records exist. Missing data is `unknown`, not zero. Prefer GitHub check timestamps and Orca/Git closeout receipts over self-reports.

| PR | Minutes to green | Fixes needing rework | Workspaces remaining at +24h | Evidence / reason |
| --- | ---: | ---: | ---: | --- |
| 1 | pending | pending | pending | |
| 2 | pending | pending | pending | |
| 3 | pending | pending | pending | |
| 4 | pending | pending | pending | |
| 5 | pending | pending | pending | |

- **Minutes to green:** from ready-for-review (or first non-draft opening) to the first passing required check on the merge candidate that actually lands. Record time spent waiting for base refresh separately when available.
- **Rework:** a proposed fix replaced or revised after failing a deterministic check or reviewer verification. Report total and denominator (number of proposed fixes).
- **Workspaces remaining:** matching dedicated workspaces still visible in Orca or Git 24 hours after the merge. Split verified intentionally retained from unexplained leftovers.
- **Decision:** keep the simple setup if check enforcement and closeout receipts work. Consider PR Steward only if repeated repair delays dominate; consider a merge queue only if concurrent merges repeatedly invalidate tested results and the repo is eligible. Require evidence before adding another tool.

## Verification

Run `python3 docs/proposals/v6-git-pilot/validate.py` and `bash scripts/validate-repo.sh`. Fixtures prove the receipt and disabled-rule contracts and use a temporary Git repo to separate text conflicts from combined behavioral failures. They don't prove the GitHub rule is enabled, a model ran, or the five-PR pilot occurred.

Source: [GitHub branch rules and their behavior](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

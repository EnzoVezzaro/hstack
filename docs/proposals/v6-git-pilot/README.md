# HSTACK v6 Git integration pilot

Keep Git, GitHub and Orca. This PR proposes a five-PR pilot and adds local checks. It does not activate a ruleset, connect a new provider, grant merge permission, or deploy anything.

## Pilot gate

1. Start with HSTACK only. Before enabling a live rule, verify that the actual required check is named `skill-contract`, runs on PRs, comes from GitHub Actions and reports success on the current combined revision. Confirm the owner has an authorized recovery path. The [disabled ruleset example](ruleset.example.json) targets only `main`: require a PR, require passing current-base CI, block ref deletion and non-fast-forward updates. Apply it only as a separately authorized repository settings change. Bind the check to its expected integration when setting it in GitHub. No paid upgrade or visibility change.
2. Give each active PR one named accountable owner and one canonical Orca worktree. Every independent experiment gets a separate, disposable rehearsal checkout, not another owner or a competing PR branch. Record the exact repository, PR number, base SHA, head SHA and Orca workspace ID.
3. Fetch the remote base and PR head. Use native Git to detect conflicts without changing a checkout; rehearse the combined change in a fresh isolated worktree. For a conflict, let GPT-6.2 Sol **or** Opus 5.5 propose the narrowest fix in the isolated checkout. The model does not own merge, release, or deletion authority. Record what each side intended and inspect the file-level diff; neither an automatic pick of one side nor a clean textual merge proves correctness.
4. Run the full `skill-contract` suite and the affected behavior/regression tests on the **combined** result. Record tested base/head and the resulting tree or commit, failing-to-passing evidence when applicable, plus reviewer. If the base or candidate changes, repeat the affected checks; never treat old green checks as valid for a new head.
5. After an authorized merge, verify the actual remote target (`v6/integration` during this batch, `main` only if separately activated) and record a workspace disposition in the **ordinary handoff** for the opted-in v6 pilot. For exact ancestry use the verified remote tip. For a squash/rebase, require a matching merged PR receipt and manual content review; patch similarity or merge status alone is not removal proof. Do not remove primary, active, unknown or changed worktrees. If retained, state owner, next action and review date. No automatic cleanup.

## Writer-lane admission and restart

1. Start with one writer lane. Before admitting a second, the PR owner records one plan keyed by repository and PR number. Include the canonical integration workspace and its owner, full base and PR head SHAs, and a lease ID. For each lane, record its named writer, separate workspace ID, assigned session, file globs, and semantic contract IDs. The PR owner owns the canonical workspace and integrates the accepted lane changes.
2. Use exact repository-relative paths or `directory/**` claims. Compare scopes by path component, including nested directories and new files that could match a claim. List the interfaces or invariants each lane may change or invalidate in a PR-wide contract inventory. Use the same ID for a producer and consumer that can invalidate the same contract, even when they edit different files. An intersection in paths **or** contract IDs blocks fanout. Missing claims, unsupported globs, or an unresolved contract also block fanout. Resolve or serialize the work before dispatch. Review each resulting diff against the claims and stop to replan if the scope expands.
3. For shared schemas, configuration, or lockfiles, name the contract owner in the inventory. Give that owner the first serial lane for shared edits, check the change on the combined candidate, and pin the resulting starting revision for dependent lanes. Recheck their claims before dispatch. A new shared edit pauses fanout until the owner resolves it in a serial lane.
4. Before resuming or assigning a writer, reconcile the latest plan and handoff against the live PR base/head, current lease, workspace HEAD and dirty state, and assigned session. Resume the existing assignment when it still matches. If its state is unknown or the handoff is stale, stop and reconcile. Reassign only after the old writer is confirmed stopped and their work is accounted for, then record a new lease before the replacement writes.
5. Integrate the lane changes and give an independent, read-only verifier the exact integrated commit SHA. The verifier must be separate from the PR owner and lane writers. Record the verifier, checks and outcomes, lease, base, PR head and integrated SHA in the handoff receipt. Before relying on it, recheck the live base/head, plan and integrated SHA. A changed plan, lease or revision invalidates the receipt. Run verification again on the current integrated SHA before counting the result.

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

### One-lane baseline versus two lanes

Use equivalent isolated rehearsals with the same starting revisions, deliverables and acceptance checks when comparing lane counts. Record the lane count and receipt for each result. For each comparison, report:

- **Verified results per hour.** Count each accepted deliverable once, using independent verification on the integrated SHA. Divide by elapsed hours from first dispatch to integrated verification or cutoff, including waiting, integration, retries and review. Use the same cutoff for both runs.
- **Rework.** Record fixes revised or replaced against fixes proposed, and time spent on those revisions and repeated checks.
- **Stability.** Record the share of integrated candidates passing independent verification on the first attempt, along with failed runs and receipts invalidated by plan or revision drift.
- **Leftovers.** At +24 hours from each run's closeout, count retained and unexplained workspaces, active leases and unfinished handoffs. Keep missing observations as `unknown`.

Keep one lane as the default unless matched evidence shows more verified results per hour without higher rework, worse stability or more leftovers. Record any incomplete comparisons in the pilot handoff.

## Verification

Run `python3 docs/proposals/v6-git-pilot/validate.py WriterLanes` for the admission and verification fixtures, `python3 docs/proposals/v6-git-pilot/validate.py` for all pilot fixtures, and `bash scripts/validate-repo.sh` for the repository suite. The lane guard evaluates declared plans and receipts offline. The fixtures also cover disabled rules, workspace closeout, and combined Git behavior in a temporary repository. Runtime Orca enforcement, GitHub activation and the five-PR comparison require live evidence.

Source: [GitHub branch rules and their behavior](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

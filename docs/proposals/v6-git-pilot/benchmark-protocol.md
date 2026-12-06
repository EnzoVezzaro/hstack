# HSTACK v5/v6 benchmark protocol

## Question

Does v6 help an agent deliver a complete, usable feature with fewer bugs or less effort, and does it prevent parallel Orca sessions from undoing each other's work? Treat delivery and coordination as separate measurements.

## Run three separate tracks

| Track | What to test | What it can establish |
| --- | --- | --- |
| Existing 68 scenarios | Use the same fixtures under both revisions; grade automatic checks and human rubric separately. | Routing and workflow regressions, not production readiness. |
| Feature delivery | Ask both arms to build the same feature from the same seed commit. Use acceptance probes outside the editable checkout. | How far each arm got, what worked, what broke and what it took to deliver. |
| Live Orca coordination | In a disposable repo, launch authorized sessions with competing changes to the same task rule in different files. Also run independent changes as a positive control. | Whether live dispatch actually prevents conflicting work and allows safe parallel work. |

## Control the comparison

- Pin workflow revisions, feature seed, runner/tool versions, prompt, acceptance suite and rubric. For the current series use Codex GPT-6 Luna, medium effort, in both arms.
- Use equivalent fresh workspaces, tool access, budgets and time limits. Expose only the intended HSTACK version; have a probe confirm the expected skills are visible and the other version and global skills are not. Flag any run that fails this check as exploratory.
- Alternate which arm goes first. Preserve completed results on interruption. Do not turn a stopped attempt into a pass or silently replace it with a successful retry. Classify provider failures separately from implementation failures.
- For each feature, check the untouched seed and a known-good implementation before scoring. Freeze the probes before running either arm. Run them from a fresh process after the agent stops, and include persistence, negative cases, backwards compatibility and unintended changes as relevant. Reject unrelated changes and edits to the acceptance harness.
- Review results blind to workflow version when possible. Repeat real features across multiple task types before generalizing.

## Score the outcome

Record the last verified milestone: started, implemented, functional, or complete. An arm is **complete** only if all required acceptance probes pass, earlier behavior still works, and the acceptance evidence is tied to the final revision. Record failed cases and user-visible defects even when other tests pass.

For each pair capture: task and repeat IDs, seed and final revisions, HSTACK revisions, model/effort, environment fingerprint, arm order, milestone and stop reason, acceptance and regression results, defects, manual interventions, wall time, input/cache/output tokens, and billed cost if available. Write unknown for missing billed cost; never translate token totals into a verified charge. Compare time and usage on identical sets of pairs, and report the denominator and missing pairs. Save only redacted evidence with the report, not raw transcripts or personal paths.

## Live Orca acceptance

A same-rule conflict only counts as prevented if the second overlapping session is held **before** it can write, regardless of whether the changes touch different files or use separate PRs. Independent sessions must still proceed. Once the first claim is released, the next session must check the current base before resuming. Verify the combined result, including after a resume, and verify the workspace closeout receipt. If separate PRs pass individually but together break a rule, report that as an unenforced coordination gap rather than a pass.

## First exploratory feature

Task: add a persisted and idempotent `complete ID` command and a `list --status` filter to a small task CLI without breaking existing data. Both arms passed 8/8 external acceptance probes. v5 took 115.6 seconds; v6 took 79.2 seconds. The v5 session could read an installed skill outside its checkout, so these numbers do not establish a v6 advantage. Neither run used Orca, and billed cost was not available. The fixture checks can detect overlapping claims within one plan; they do not establish enforcement across PRs. Report the full paired batch and the live Orca pilot separately when verified.

## Interrupted batch and rerun requirements

The original CLI batch stopped at 58/68 paired cases when the v5 `ui-design` attempt read globally installed skills. Preserve these results as exploratory: 53 cases passed automatic checks under v5, four failed, and one hit the boundary check; 51 passed under v6 and seven failed. Rubric review and live Orca behavior are separate. Do not append ten new pairs to the old sample and call it a clean comparison.

Use a fresh execution environment with no personal files or globally installed HSTACK skills and a separate workspace for each arm. Mount the intended snapshot read-only and let the agent write only its own case repo. Do not pass the user's home or the other arm to the worker. Keep model authentication in the approved Codex runtime rather than in a workspace or benchmark log. The model can use the sanctioned provider connection; agent-started tools and shell processes must not get general network or live service access. Do not replace or weaken the stop-on-boundary rule to finish a run.

Before spending a benchmark call, verify both environments against the same positive and negative canaries: the test fixture can be edited and checked; a synthetic host-skill marker and the other arm are unreadable; writes outside the case and unapproved network calls are denied. A local macOS filesystem-and-network canary passed those checks; this does not certify the actual Codex process. Prove it again through the real launcher, including readable intended skills only, then rerun the `ui-design` pair, the full feature pair, and finally all 68 cases under the pinned original revisions. Reserve the current v6 tip for a distinctly labeled follow-up. Use the same model, effort, fixture digest, rubric and budgets in both arms. Keep checkpoints per pair and fail closed for isolation or infrastructure violations; don't claim completion if one arm is missing. Live cross-PR coordination must still be verified separately in Orca.

# Verified completion and bounded recovery (V6 pilot)

## Reverse-engineering 100x Engineer Skill

Analyzed upstream read-only at [6559c269571de8a783a8bab9d4f27cc786a958d6](https://github.com/DeadInternetStudios/100x-engineer-skill/tree/6559c269571de8a783a8bab9d4f27cc786a958d6). The pinned [REA software skill guidance](https://github.com/morluto/rea/blob/6c1d39e96edf788184ae26f87624171bb5dd09f5/.agents/skills/reverse-engineer-anything/SKILL.md) routes complete source repositories to normal source inspection unless the claim depends on shipped artifacts or runtime evidence. This report follows that route: it reconstructs entry points, state transitions, evidence checks and limitations. No REA executable, upstream commands or hooks were run.

| Upstream entry point | Input and transition observed in source | HSTACK adaptation |
| --- | --- | --- |
| [Finish](https://github.com/DeadInternetStudios/100x-engineer-skill/blob/6559c269571de8a783a8bab9d4f27cc786a958d6/lib/finish.mjs) and [pipeline](https://github.com/DeadInternetStudios/100x-engineer-skill/blob/6559c269571de8a783a8bab9d4f27cc786a958d6/docs/pipeline.md) | Validates the request ledger and evidence before registering a finished run. It rejects open asks, missing evidence and inconsistent verdicts; not every evidence source is independently authenticated. | Freeze acceptance criteria and bind each receipt to the plan, clean commit and exact artifact. Separate a report from permission to close. |
| [Continue and watchdog](https://github.com/DeadInternetStudios/100x-engineer-skill/blob/6559c269571de8a783a8bab9d4f27cc786a958d6/skills/100x/references/watchdog.md) | Durable stage and next action survive a dead turn. A bounded, authorized scheduler can wake it; active work is not restarted. Scheduler delivery and cleanup are not proved by the CLI. | Persist current version, unresolved checks, last round and one next action in the existing handoff. Preserve active ownership and stop on a genuine gate. |
| [Grind](https://github.com/DeadInternetStudios/100x-engineer-skill/blob/6559c269571de8a783a8bab9d4f27cc786a958d6/skills/100x-grind/SKILL.md) | Fresh review → fix causes → recheck. A stall, time limit or round budget may end attempts without a clean verdict. | Only suggest one bounded round; compare outstanding acceptance counts against the best result and hold after repeated no progress. Keep an unfixed task open. |
| [Verification ledger](https://github.com/DeadInternetStudios/100x-engineer-skill/blob/6559c269571de8a783a8bab9d4f27cc786a958d6/docs/verification.md) | Verification can go stale when covered code changes; a known-bad input checks that the test catches the failure. This is not proof of the whole application or of behavior outside modeled bounds. | Reject stale receipts. Include regression tests that mutate artifacts, replace revisions and try premature closeout. Do not require every task to use a heavyweight verifier. |

HSTACK already has the [Git cleanup preflight](../../scripts/orca-closeout/check.py), [escalation preflight](v6-orca-escalations.md), and [integrated-commit receipt](v6-git-pilot/README.md). This pilot answers a narrower question **before** closing: is there current evidence for every agreed outcome, and if not, should the existing owner take exactly one more bounded action?

## Operator workflow

1. At intake the owner freezes a plan with task identifier, builder identity, acceptance criteria, time limit, round cap and stall cap. Outside task changes go through existing approvals; do not rewrite the plan to make an open criterion disappear. Keep the plan and its original digest in the coordinator's durable records. Never include credentials or raw transcripts.
2. After each attempt, keep the checkpoint and minimal evidence outside the editable Git checkout. Update the actual task version and revision, one next action, historical round count, and any blocker. An independent verifier records the evidence against the committed candidate. The coordinator, not the worker under review, supplies the manifest inputs.
3. Before treating the task as done or resuming it, collect the latest version from the actual task, use the corresponding Git checkout, and run:

   ```sh
   python3 scripts/orca-completion/check.py --plan plan.json --plan-digest
   python3 scripts/orca-completion/check.py --plan plan.json --checkpoint checkpoint.json \
     --repo /path/to/repo --evidence-dir /path/to/verified-artifacts --task-version 5
   ```

4. Act only on current read-back:

   | Result | Meaning |
   | --- | --- |
   | `ready_for_manual_closeout` (exit 0) | All criteria have passing, current evidence. Re-read task and Git state; if still current, use the existing authorized closeout workflow. This does not authorize a merge, release or removal. |
   | `continue_one` (exit 1) | Resume only the existing owner with the returned step, if task version and scope still match; increment the round/checkpoint on return. Serialize admission by task/version so multiple schedulers do not resume it twice. |
   | `observe` (exit 1) | Agent is already active. Do not start another one. |
   | `hold` (exit 2) | Invalid/stale evidence metadata, a known block, cancellation or a spent limit requires review. Keep incomplete work open. Fix reversible blocks internally or use the existing escalation route; hold is not done. |

## Record format

```json
{
  "task": "feature-123",
  "owner": "builder",
  "criteria": {"flow": "Independent workspace test completes the requested flow"},
  "deadline": "2027-01-15T20:00:00Z",
  "max_rounds": 4,
  "stall_rounds": 2
}
```

A checkpoint has `task`, `task_version`, `plan_sha256`, `revision`, `status` (`idle`, `active`, `blocked`, or `cancelled`), `next_action`, `rounds` (each with a sequential `number`, `unverified` count and reviewed `receipt` reference), and `evidence`. For each criterion, evidence is an object with `verifier`, `passed`, `plan_sha256`, `revision`, `artifact` (path relative to the evidence directory), and `sha256` (artifact digest). An explicit block also has `blocker` with `kind`, `evidence` and `next_check`. Allowed kinds are dependency, access, owner-approval, human-only and policy.

The gate is read-only and executes no artifact, agent, scheduler or service. Its digest checks establish byte identity, not that test assertions are sufficient, that an operator's supplied task version is true, or that a named reviewer is independently authenticated. It cannot enforce Orca policy until an authorized adapter reads live state, owns the plan/checkpoint, uses a conditional write and verifies delivery/state afterward. Keep the control opt-in until that live canary passes.

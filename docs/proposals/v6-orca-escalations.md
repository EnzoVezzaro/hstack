# V6 Orca escalation preflight

An operational decision is work for the CEO and its owning agent, not an approval for the owner. Apply this preflight before creating a decision gate or moving an item to **Needs you**. It does not grant permission to spend, publish, sign in as someone else, or expand an existing grant.

| Actual blocker | Route | Evidence and follow-through |
| --- | --- | --- |
| An authorized choice, editorial judgment or QA remains | **In progress**, named agent | Decide or delegate independent verification. Keep the acceptance check open until it passes. |
| CI, provider capacity, ordinary access or another dependency is missing | **Waiting**, named agent | Try authorized alternatives first. Record what failed and when it will be rechecked. Reassign work that can proceed now. |
| The action is outside the current agent's authority | **Internal escalation** | Follow the existing chain and keep the out-of-scope action stopped. An approval mandated by policy still applies. |
| A new monetary commitment needs approval | **Needs you** | One item per commitment. Include a maximum amount and currency, beneficiary, cost basis, no-cost alternative and one question. Do not spend while waiting. |
| A service actually requires the account owner to perform a personal step | **Human handoff**, not an operational approval | Verify the requirement and try authorized alternatives; then hand off just the unavoidable step. Resume afterward. Lack of access by itself is not evidence of a personal requirement. |

For example, a director owns reviewing a video; a missing authorized browser session starts as access troubleshooting; a provider explicitly requiring identity verification is a separate handoff. None makes unfinished work **Done**. Keep unrelated tasks moving regardless of the route.

## Run it

```sh
python3 scripts/orca-escalation/check.py < escalation-input.json
```

The input holds a proposed action and a fresh snapshot from the Orca adapter. The caller first reads the exact item/version and resolves the actual blocker, then constructs the two records. Do not put credentials, personal information or private transcripts in either record. A non-owner route example:

```json
{
  "proposal": {
    "item_id": "item-1",
    "expected_version": 3,
    "reason": "access",
    "owner": "project-director",
    "next_action": "recheck the authorized integration session",
    "next_check_at": "2026-12-07T12:00:00Z",
    "evidence_ref": "access-probe-1"
  },
  "snapshot": {
    "item_id": "item-1",
    "version": 3,
    "closed": false
  }
}
```

The accepted reason strings, in table order, are `operational-decision` / `verification`, `dependency` / `access`, `outside-authority`, `spend`, and `required-human-step`. Before either owner route, the snapshot must also have `inventory_complete: true` and `open_escalations`, a list of `{"item_id": "...", "boundary_key": "..."}` objects for matching owner-wide open gates/handoffs and all pages read. Derive the proposal's `boundary_key` from the actual blocked commitment or personal step, not a new random identifier each time. If one exists, reuse it without another notification. Spend also takes `max_amount` (decimal string), `currency`, `beneficiary`, `cost_basis`, `no_cost_alternative` and `question`. Personal handoff also takes `service`, `manual_step`, `authorized_alternatives_checked` and `platform_requires_person: true`. A scoped internal link to evidence is required for every route.

## Runtime boundary

For the two ordinary status moves only, the JSON result supplies versioned `orca_argv` for the existing item. Execute it as an argument array, not a shell string, from the item’s owning bot chat and only if authorized. Owner/approval routes deliberately do not output an automatic write command. The preflight recommends a route. It does not call Orca, create tasks, enforce platform permissions, verify free-form assertions, approve spending, or run a scheduler. The existing adapter must re-read the item before writing, use the returned version for a conditional update where available, and serialize owner notifications by boundary. Retry on a stale version without sending again. If the runtime cannot provide a complete inventory or serialize the write and notification, don't send a new owner ping through this path. Read back the actual status/receipt after any authorized write; if the next check is required, schedule or assign it through the runtime rather than assuming a date string wakes an agent.

Run `python3 scripts/orca-escalation/test_check.py` for offline entry-point regression tests. The repo's `skill-contract` check includes these cases. Passing CI does not prove that an installed Orca runtime invokes this preflight. Before enabling a live enforcement claim, capture a controlled authorized canary showing that an operational decision resumes, an unavoidable human step gets at most one handoff, stale item state blocks, and a spending request stops without making a charge.

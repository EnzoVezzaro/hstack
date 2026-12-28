# One-page design review protocol

## Project index (editable Markdown)

| Sheet ID | Purpose / one question | Owner | Revision | Decision status | Implementation status | Source | Render | Test IDs |
|---|---|---|---|---|---|---|---|---|
| OVERVIEW | What player experience connects all major systems? | TBD | r1 | proposed | not checked | TBD | TBD | TBD |
| SYS-01 | How does this particular mechanic succeed, fail and recover? | TBD | r1 | proposed | not checked | TBD | TBD | TBD |

Use stable IDs across sheets, save previous revisions, and link detailed data/technical specs where genuinely needed. Record the exact evidence for any owner-approved decision and use separate implementation status. A proposal is not an approval.

## Per-sheet acceptance

- [ ] Declared page size/orientation, page count exactly one for the exported sheet. Important design information is visible without scrolling. No clipped content, overlapping diagrams, inaccessible typography, or accidental second page. If the renderer is absent, mark **not checked**.
- [ ] A reader can describe the intended player goal/action/feedback/outcome after seeing the sheet; visual form fits the gameplay question. Include the relevant paths for failure, edge cases and recovery, not just a happy path. Multiple discrete questions get separate sheets, not tiny text.
- [ ] A separate reviewer can trace the player-facing rules and identify unresolved states without inventing values or relying on an unexplained diagram color. Use legend, labels and relationships; do not rely on color alone.
- [ ] All approved rules, historical constraints, asset rights and cross-sheet references preserved; newly proposed mechanics and TBDs distinguishable. No copied proprietary illustration or source art.
- [ ] Each measurable criterion is linked to a test ID or marked unresolved. Implementation status is grounded in actual observed build/revision and runtime evidence when available. No chart, PDF or screenshot passed as playtest evidence.

## Example review cases (synthetic)

| Test ID | Condition | Expected behavior | Actual result / evidence |
|---|---|---|---|
| T01 | Courier selects a route and finds a resident | Clear feedback and next objective appear | Not checked |
| T02 | A bridge is blocked | Explain the missing condition, allow an alternate route | Not checked |
| T03 | Attempt fails | Return to checkpoint and preserve banked progress; retry | Not checked |
| T04 | Print sheet at declared A4 landscape | One page; labels and callouts visible | Render check only, never runtime proof |

## Handoff record

Game revision / sheet ID + revision; owner and independent reviewer; actual checked source and render; decision changes and rationale; open questions; explicit implementation test status/evidence; next work, approval and stop condition. Do not quietly replace existing decisions while resolving ambiguities.

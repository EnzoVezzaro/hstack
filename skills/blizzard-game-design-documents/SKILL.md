---
name: blizzard-game-design-documents
description: "Use when designing, auditing, reviewing or iterating a game design document, visual gameplay system, mechanic, campaign, level, progression or interconnected game rules."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer3,gaming,game-design,documentation"
---

# Blizzard-style game design documents

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Other H Stack skills are **optional companions**, not installed with this skill. This is an independent workflow inspired by Stone Librande's public *One-Page Designs* talk and his later SimCity examples, not official Blizzard documentation, tooling or endorsement. See [source evidence](references/source-evidence.md), [document template](references/one-page-template.html), and [review protocol](references/review-checklist.md).

## HSTACK V6 role

Director owns design and acceptance; T0 drafts the diagrams and sources, T2 reviews consequential game rules, a separate reviewer/playtester checks whether the diagram communicates the rule and whether the build does what the document says. Owner-approved decisions take precedence over proposed improvements. Do not change approved story, mechanics, facts or constraints silently.

## Mode and scope

`/blizzard-game-design-documents <project> [audit|design|review|iterate] [feature]`

- `audit` (default): inspect existing GDD, approved decisions, code, actual playable build and gaps; do not edit.
- `design`: produce an editable one-page overview and one sheet per requested gameplay question; draft new rules explicitly as proposals. No code change is implied.
- `review`: inspect document layout and logic, record contradictions, ambiguous transitions and missing states; use a real playtest if a suitable build is available. Do not mark proposed mechanics as implemented.
- `iterate`: revise the specific approved design sheet from feedback, retaining prior revision and decision log. Route code changes to the Director under an assigned implementation scope.

## Workflow

1. Resolve the exact project, existing canon and current build/revision. Ask what the player wants to feel/do and which concrete design question needs answering. Separate approved rules, observed behavior, proposals and unresolved questions; preserve history, provenance, constraints and other sheets. If facts are time-sensitive, verify them from sources rather than inventing them.
2. Establish a one-page **game overview**: player fantasy, target audience and platform, one core loop, 2–4 design pillars, interacting systems and key progression arc. Use a small visual system map to show how features connect. Link the distinct feature sheets by stable IDs. Do not use a marketing pitch, giant requirements wall or art mood board as the design.
3. Create one sheet for each bounded question. State the desired **player experience** and the **implementation-facing rule**. Show the central relationship visually: flow/state diagram for inputs, feedback, outcomes and failure/retry; timeline/storyboard for pacing; map for space and traversal; matrix for roles, skills, gates and combinations; annotated UI or schematic for information and relationships. Include key inputs, transitions, feedback, edge cases and test cases. Record parameters only when known; label TBD rather than invent. Make graphics original and editable; never reproduce source slides or copyrighted examples.
4. Keep the key information visible on one declared page without scrolling or hidden essential rules. Use a clear title, purpose, main visual, legend, readable callouts, whitespace and compact notes. Use consistent terminology/colors/shapes across sheets. Choose an adequate page size and orientation; if a review finds the page unreadable or the rule confusing, split by question or simplify the mechanic with approval instead of shrinking text or concealing branches. Link supporting prose, technical documents, art and detailed data; one-page documents do not replace everything.
5. Use the [template](references/one-page-template.html) as a starting point or the project's existing editor. Deliver editable source (SVG, HTML, Markdown with diagram source or equivalent) and an actual rendered page when a renderer is available. Inspect PDF or screenshot at normal scale: one page, no clipping, legible labels, complete visual flow, no blank accidental pages. For every important transition, normal case, failure, retry and boundary assign a test ID. If a rendering tool is missing, mark layout as unverified, not passed. Review with a second reader; invite annotations and explicitly resolve/record changes.
6. Connect the sheets to implementation: map tests to code or actual game interactions; confirm current behavior in the playable build, and distinguish planned, observed, blocked or rejected. Track timing, performance and other measured acceptance criteria only if actually measured. Use `game-art` for production assets, `visual-test`/`verify-and-fix` for real user-flow QA and `game-distribution` for a separately approved release. A diagram or rendered PDF is not a game test. Update page revision and change log upon validated feedback; keep prior accepted rules until superseded by the owner.

## Deliverable

Project/revision; index of one-page sheets (one purpose each), editable sources and verified page exports; trace from design decisions to test IDs, evidence and gaps; independent review notes and explicit pending decisions. For each sheet report page count, dimensions and readability, what was actually reviewed/playtested, and next action. No historical skill use or successful gameplay is claimed from merely producing documents.

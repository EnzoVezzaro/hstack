# HSTACK v6 promotion drafts — not posted

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="../../assets/h-stack-banner.png">
    <img src="../../assets/h-stack-loop.gif" alt="H Stack banner: camo blocks with code, notes, a brain, and game panels connected by a pulsing gold path" width="90%">
  </picture>
</p>

These are review drafts for the existing v6.0.1 implementation. They do not announce a new release or imply that a launch has occurred. Dates, audience size, adoption, performance, endorsements, pricing, and channel eligibility are intentionally omitted.

## LinkedIn

**Images:** the three-image carousel below, exported at 2400 × 1254 each. An animated GIF preview cycles through all three slides at 1200 × 627. The older single-image exports in `docs/releases/` are retired. Review the images and public repository visibility before any post.

**Existing post context:** second LinkedIn post — https://www.linkedin.com/feed/update/urn:li:activity:7530986617851920384/

**Draft-only image set:** three landscape images for owner review, each authored on a 1200 × 627 SVG canvas and exported to PNG at 2× (2400 × 1254). SVG sources, PNG exports, and the animated overview are in [`assets`](assets/). The individual PNGs are the carousel slides; the GIF is a looping preview of the sequence. The dark technical layout uses a near-black grid, white and gray hierarchy, restrained red accents, panels, and compact diagrams. The copy explains only the implemented v5-to-v6 transition documented in the repository. The slides use plain language for ownership, bounded parallel work, and evidence-based closeout. The linked post's dated token, request, cost, and profile metrics are not current evidence and are not repeated or attributed to HSTACK. No account access or posting is part of this draft.

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/hstack-v6-linkedin-01.png">
    <img src="assets/hstack-v6-linkedin-animated.gif" alt="Animated three-slide HSTACK v6 overview, from reusable skills to bounded work and evidence-based closeout" width="100%">
  </picture>
</p>

- [`assets/hstack-v6-linkedin-01.png`](assets/hstack-v6-linkedin-01.png) (source: [SVG](assets/hstack-v6-linkedin-01.svg)) — "From skills to a working system": V5's reusable skills and the v6 workflow for planning, ownership, and closeout.
- [`assets/hstack-v6-linkedin-02.png`](assets/hstack-v6-linkedin-02.png) (source: [SVG](assets/hstack-v6-linkedin-02.svg)) — "Run independent tasks in parallel": what the planner starts, what it holds, and why the owning coordinator dispatches the work.
- [`assets/hstack-v6-linkedin-03.png`](assets/hstack-v6-linkedin-03.png) (source: [SVG](assets/hstack-v6-linkedin-03.svg)) — "Check the work before closeout": acceptance criteria, exact-revision checks, next actions, and escalation routes.
- [`assets/hstack-v6-linkedin-animated.gif`](assets/hstack-v6-linkedin-animated.gif) — an animated, looping overview of all three slides; use the individual PNGs for the carousel.

Every image embeds the repository's exact `assets/brand/hstack-avatar.png` (448 × 448) as the mascot, drawn at 112 × 112 on the canvas so the 2× export shows it at an exact 2:1 scale. The embedded base64 bytes decode to a file identical to the source (SHA-256 `eb88c46c26b9dd08a318343f054b24385669ae49fc77205e95b001b85f72b0ae`). The PNGs were rendered from the SVG sources with `rsvg-convert`. Fonts fall back from Avenir Next and Menlo when the SVGs are opened elsewhere, so use the PNGs for posting.

**Status:** unposted follow-up comment for owner review. It continues the existing post and has not been posted.

**Continues:** https://www.linkedin.com/feed/update/urn:li:activity:7530442991052685313/

LinkedIn follow-up comment:

The hard part of parallel agent work is deciding what can safely start together.

HSTACK v6 adds an Orca-backed workflow around that decision. Orca records live tasks, workers, and worktrees. The planner proposes which independent tasks can share a wave; the owning coordinator dispatches them.

When tasks share paths or depend on unfinished work, the planner holds them with an owner and a next check. Before closeout, the coordinator checks acceptance evidence against the exact revision.

This carousel describes the implemented v6.0.1 workflow. It is not a benchmark, and the planner does not dispatch work automatically.

Source and implementation details: https://github.com/EnzoVezzaro/hstack

#AgenticCoding #DeveloperTools #OpenSource

## Product Hunt

**Status:** draft only. Product Hunt rules, listing readiness, category, maker profile, and eligibility have not been checked. Do not submit from this draft.

**Name:** HSTACK

**Tagline:** Reusable workflows for evidence-led, multi-repo agent work

**Description:** HSTACK is a collection of reusable agent skills and an Orca-backed CEO workflow. Its v6 implementation plans bounded independent work, leaves shared dependencies with an owner, and checks completion against evidence on the reported revision. The supported live backend is Orca; runtime-neutral actors and automatic scheduling are not included claims.

**Maker comment:** HSTACK grew from a multi-repo skills playbook into a documented Orca operating workflow. The v6.0.1 implementation includes a bounded parallel planner, completion and escalation checks, and a scoped installer for an existing CEO skill. The source and limitations are documented in the repository.

## Other channel ideas for owner review

No channel shortlist is asserted. The requested source, Agentix `startup-distribution-channels.md`, was not found in the permitted workspace checkout/search. The following are unverified candidate ideas based only on apparent subject fit; verify current rules, access, eligibility, audience fit, and public repository readiness before use:

- Hacker News: technical discussion of the Orca coordination and evidence model.
- Relevant agent tooling communities: a source-led walkthrough, if community rules permit project promotion.
- GitHub repository documentation: the most direct source destination, subject to owner decision about repository visibility.

LinkedIn, Instagram, and X remain no-post. No external account activity or paid distribution is part of this draft.

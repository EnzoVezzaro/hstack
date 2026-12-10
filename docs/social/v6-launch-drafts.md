# HSTACK v6 promotion drafts — not posted

These are review drafts for the existing v6.0.1 implementation. They do not announce a new release or imply that a launch has occurred. Dates, audience size, adoption, performance, endorsements, pricing, and channel eligibility are intentionally omitted.

## LinkedIn

**Images:** the three-image carousel below, exported at 2400 × 1254 each. The older single-image exports in `docs/releases/` are retired. Review the images and public repository visibility before any post.

**Existing post context:** second LinkedIn post — https://www.linkedin.com/feed/update/urn:li:activity:7530986617851920384/

**Draft-only image set:** three landscape images for owner review, each authored on a 1200 × 627 SVG canvas (LinkedIn's 1.91:1 link-image ratio) and exported to PNG at 2× (2400 × 1254). SVG sources and PNG exports are in [`assets`](assets/). They use a dark technical layout: near-black grid, white and gray hierarchy, restrained red accents, panels and compact diagrams. These visuals explain only the implemented v5-to-v6 transition documented in the repository. The linked post's dated token, request, cost, and profile metrics are not current evidence and are not repeated or attributed to HSTACK. No account access or posting is part of this draft.

- [`assets/hstack-v6-linkedin-01.png`](assets/hstack-v6-linkedin-01.png) (source: [SVG](assets/hstack-v6-linkedin-01.svg)) — "The V6 Shift": V5 skills playbook to V6 Orca-backed CEO workflow, the four implemented anchors (Orca as system of record, HSTACK policy, a default cap of four concurrent starts, a pinned single-CEO install with rollback) and the five operating layers from `docs/hstack-v6.md`.
- [`assets/hstack-v6-linkedin-02.png`](assets/hstack-v6-linkedin-02.png) (source: [SVG](assets/hstack-v6-linkedin-02.svg)) — "Bounded Parallel": the `scripts/orca-parallel/plan.py` wave planner, its input gates (snapshot age, identity match, coverage, cap, unknown workers holding capacity), which lanes start or are held, and its read-only output fields.
- [`assets/hstack-v6-linkedin-03.png`](assets/hstack-v6-linkedin-03.png) (source: [SVG](assets/hstack-v6-linkedin-03.svg)) — "Done Means Evidence": the completion lifecycle and actions from `scripts/orca-completion/check.py`, escalation routes from `scripts/orca-escalation/check.py`, installer actions from `scripts/install/install-ceo-v6.sh`, and what v6.0.1 does not claim.

Every image embeds the repository's exact `assets/brand/hstack-avatar.png` (448 × 448) as the mascot, drawn at 112 × 112 on the canvas so the 2× export shows it at an exact 2:1 scale. The embedded base64 bytes decode to a file identical to the source (SHA-256 `eb88c46c26b9dd08a318343f054b24385669ae49fc77205e95b001b85f72b0ae`). The PNGs were rendered with headless Chrome. Fonts fall back from Avenir Next and Menlo when the SVGs are opened elsewhere, so use the PNGs for posting.

**Status:** unposted follow-up comment draft for owner review. It is not a standalone launch post and has not been posted.

**Continues:** https://www.linkedin.com/feed/update/urn:li:activity:7530442991052685313/

Follow-up comment text:

Multi-agent coding has a funny habit of working beautifully right up until five agents all decide they own the same file. That is roughly where this project started: after five versions and 62 Agent Skills, the question was no longer whether agents could write code, but who owns each piece of work and what proves it is finished.

The v5-to-v6 change is about that question. HSTACK v6 runs on Orca, which keeps a live task and worktree record. HSTACK plans bounded, independent lanes, so shared dependencies stay with an owner and wait rather than being counted as parallel progress. Completion is checked against revision-linked evidence, so a claim of done has to point at the reported revision.

This is a description of the implemented workflow, not a new release announcement or a benchmark. Source and limits: https://github.com/EnzoVezzaro/hstack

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

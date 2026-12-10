# HSTACK v6 promotion drafts — not posted

These are review drafts for the existing v6.0.1 implementation. They do not announce a new release or imply that a launch has occurred. Dates, audience size, adoption, performance, endorsements, pricing, and channel eligibility are intentionally omitted.

## LinkedIn

**Image:** `../releases/hstack-v6-system-linkedin.png` (1200 × 627, static). Review the image and public repository visibility before any post.

**Existing post context:** second LinkedIn post — https://www.linkedin.com/feed/update/urn:li:activity:7530986617851920384/

**Draft-only carousel assets:** three versioned 1080 × 1350 slides for owner review; SVG sources and PNG exports are in [`assets`](assets/). These visuals explain only the implemented v5-to-v6 transition documented in the repository. The linked post’s dated token metrics are not current evidence and are not repeated or attributed to HSTACK. No account access or posting is part of this draft.

- `assets/hstack-v6-linkedin-01.svg` / `.png` — the operating-model shift; V5 remains historical context.
- `assets/hstack-v6-linkedin-02.svg` / `.png` — Orca live state and HSTACK’s bounded, dependency-aware planning.
- `assets/hstack-v6-linkedin-03.svg` / `.png` — revision-linked verification and guarded closeout.

The slides use the repository’s exact `assets/brand/hstack-avatar.png` logo.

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

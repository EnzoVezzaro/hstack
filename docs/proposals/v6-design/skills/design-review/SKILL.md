---
name: design-review
description: "Review a real UI revision independently for design quality, accessibility, and usable interactions."
---

# Independent design review

1. Compare the exact candidate against the brief and baseline. [Jury](https://github.com/juliobsz/skills/tree/main/jury) can inform a rubric for hierarchy, typography and interaction. [Hallmark](https://github.com/Nutlope/hallmark) can help flag generic or inconsistent choices. Report findings with evidence, not as an official award or certification.
2. Reuse canonical interface-check, visual-test and applicable contrast/anti-slop review. Capture desktop and mobile; verify keyboard order, visible focus, contrast, reduced motion, overflow and the key user action. Check relevant loading, empty and error states.
3. Resolve blockers only in build mode and within authorized scope; repeat the exact failing probe. Audit-only produces findings without editing. Browser/tool unavailable means **partial**, never a pass. A rubric score, screenshot alone, or an agent's claim cannot replace functional verification.
4. Return severity, affected viewport, actual/expected behavior, evidence tied to a Git revision, and the smallest fix or next step.

---
name: design-build
description: "Build an authorized interface using existing components, optional React Bits references and a single visual direction."
---

# Component and page build

1. Start with the project's own components, tokens and content. Use [Hallmark](https://github.com/Nutlope/hallmark) as a reference for a clear composition and avoiding generic layouts; use [Awwwards](https://github.com/juliobsz/skills/tree/main/awwwards) as an optional reference when a brief actually calls for editorial polish or expressive interaction. Pick one direction, not a pile of presets. Don't invent ratings, testimonials, or product data.
2. Use [React Bits](https://github.com/DavidHDev/react-bits) selectively for a needed React interaction if the project and license allow it. The optional [shadcn MCP](https://ui.shadcn.com/docs/registry/mcp) can inspect a configured registry; do not configure or install it here. Review item source, transitive dependencies, performance, keyboard behavior and reduced-motion fallback before adopting. React Bits' current [Commons Clause terms](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md) restrict redistribution/resale of components; never bundle them into HSTACK or a distributable starter. Use a native or existing component if rights, capability, fit or approval is unclear.
3. Scope changes to one screen or component set. Include responsive states and relevant empty, error and loading states. Keep the diff reviewable. Report items selected or rejected, runtime checks, and allowed fallbacks. No external asset upload or unreviewed dependency installation.

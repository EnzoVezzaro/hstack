---
name: game-art
description: "Use when a game project needs sprite art, character animation, props, maps, tiles, visual effects or game-ready asset validation."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer4,gaming"
---

# Game art

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Other H Stack skills are **optional companions**, not installed with this skill.

Use [Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge/tree/5375f7d274acc40ef20638d9bcc9777dc6eba599) (MIT, v1.0.0) as an optional, pinned external workflow. See [integration and validation](references/agent-sprite-forge.md). Do not install, execute an unreviewed skill, send private assets or spend by default. Existing provider access is not consent for API charges. Prefer existing art, an already authorized no-cost host tool or deterministic offline processing; stop if new media generation has no allowed route.

1. Resolve the named game repo, existing style reference, asset contract, engine, logical dimensions, alpha, palette, frame order, duration and anchors. Keep original and editable source.
2. Approve one master still per character, inspect at actual play size. Batch action requests only after approval.
3. Choose the optional upstream path: `generate2dsprite` (still, sheets, packaging), `video2dsprite` (one approved image-to-video clip per action, frame repair), `generate2dmap` (map/terrain/prop/layout), `codeart2d` (deterministic authored art), `generate2dmedia` only with a permitted explicit provider. Do not call its automatic provider fallback.
4. Work in a candidate output directory, not live assets. Normalize and validate against the target game's own rules; reject wrong colors, frames, identity, anchors, scale, alpha, timing or historical/content constraints. Retain asset provenance and permissions. Imports go through the existing engine adapter and tests, never replace the game with a demo.
5. Play the actual game and compare matched before/after captures, animation timing, gameplay/collision, memory and asset sizes. Independently review before integrating. Show the human the intended visual direction; approval of one sample is not approval of a full batch.
6. Report exact upstream revision, provider/cost, inputs, output hashes, time/size, test results, actual in-game evidence, and what remains unverified. No fabricated AI generation, quality or performance claim.

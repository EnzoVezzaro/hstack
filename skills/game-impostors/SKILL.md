---
name: game-impostors
description: "Use when optimizing large 3D game scenes with multi-view impostor atlases, billboard LODs, vegetation, distant props and measurable frame-time or memory budgets."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer3,gaming,3d,performance"
---

# Game impostors — preserve the picture, reduce distant geometry

Shared rules: [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Other H Stack routes are **optional companions**, not installed dependencies. This is an original engine-agnostic adaptation of a creator's public description of multi-view impostors and independent graphics documentation, not a reproduction of a video or its tool. See [source evidence](references/source-evidence.md) and [reference experiment](references/experiment.md).

## Scope

`/game-impostors <project> [audit|prototype|benchmark|integrate]`

Director owns thresholds and acceptance; T0 inventories or bakes, T1 implements a bounded experiment, independent reviewer checks visual and performance evidence. Resolve the real project, branch, renderer version, target device, asset rights, disk budget and any active worker. Use an isolated experiment; do not interrupt a running game or replace an existing production asset without approval. Audit is read-only; other modes require scoped edits. No paid plugins, unapproved downloads or engine replacement.

## Workflow

1. Profile the actual playable scene first: fixed camera path (including movement), resolution, quality, device, lights, shadows, instance count, p50/p95/p99 frame time, GPU/CPU where instrumented, draws/triangles, texture memory and load. Establish a same-scene full-mesh baseline and a mesh-LOD/instancing control. Only try impostors where geometry, draw or animation cost is material; a fill-rate-bound scene may regress.
2. Select static, distant, repeatable assets (trees, rocks, facades), excluding foreground hero assets, collision-sensitive or deforming actors unless explicitly tested. Preserve original meshes, interactions, colliders and IDs. Choose ring samples for near-horizontal cameras, hemisphere for above-ground views, or sphere for all directions; pick view count/atlas size from measured angle and projected screen-size error, not a mandated 144. Budget channels, mips, padding and residency. A single image sprite or fixed billboard is not a multi-view impostor; angularly distinct captures and selection/interpolation are required for the latter.
3. Bake rights-cleared source geometry from reproducible camera orientations at constant scale, bounds and pivot. Pack silhouette/alpha and color into an atlas or texture arrays; for relighting capture material/normal and optionally depth data in defined coordinate spaces. Keep color/data color spaces distinct. Use per-tile mip isolation/gutters or texture arrays; record camera directions, UV rects, units, pivot, channels, color space and source hash. Avoid baking changing light into albedo.
4. Build a camera-facing mesh/card or cutout, selecting angular neighbors and blending in linear space with consistent alpha, premultiplication and depth handling. For full-view impostors use an octahedral/other tested spherical mapping with seam tests; interpolate/reproject depth where needed to avoid ghosting. Use instancing where supported, handle per-instance rotation and scale, and retain mesh close-up, unsupported view/animation and missing-atlas fallback. Set screen-size thresholds with hysteresis; dither or otherwise validate transitions rather than hiding pops. Match shadow style, fog and lighting; keep runtime capture/bake off critical gameplay paths. For Three.js adapt to the project's actual WebGL/WebGPU material API, not hypothetical compatibility.
5. Run the [experiment](references/experiment.md). Compare equal-content full meshes, mesh LOD, single-view impostors and blended views. Preset camera path includes orbit, boundaries, grazing and near/far views; inspect side-by-side images and motion for silhouettes, shimmer, ghosting, popping, shadow/contact, lighting or alpha artifacts. Measure warm runs plus cold-load/bake cost, GPU/CPU where available, texture residency and total frame pacing, not theoretical triangle savings alone. Test low-end mobile and target hardware where available; preserve physics/gameplay correctness. For 60 Hz the nominal frame budget is 16.67 ms; report actual sustained pacing rather than average FPS alone.
6. Retain fallbacks, document known limits and qualify per asset or scene. Only integrate a candidate meeting pre-agreed visual and frame-time thresholds with no gameplay regression; if unavailable, report unverified. Use `game-art` for asset QA and `visual-test` or `verify-and-fix` for actual runtime checks. Production publication requires its own scope.

Report project/revision, source asset hash and settings, atlas/manifest paths, exact hardware/runtime, quality screenshots and measured frame-time distributions plus memory and gameplay checks, chosen thresholds and result, independent review, fallback and blockers. A math test, screenshot or creator's reported speedup is not target-device performance evidence.

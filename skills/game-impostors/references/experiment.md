# Minimal controlled experiment

Use the current renderer and a rights-cleared static tree/prop. Keep a single deterministic instance placement and camera path for all configurations: A original mesh; B mesh LOD + instancing; C nearest atlas view; D blended adjacent atlas views. For ring-only cameras begin with 8 or 16 uniformly spaced angles; add hemisphere/sphere only when required. Test all views actually used, with near mesh fallback and a fixed warmed-up path. Capture color and alpha separately where the renderer expects straight alpha; specify normal/depth formats if used. A 12×12 atlas with 128×128 RGBA8 tiles including no padding is 1536² pixels, about 9 MiB for one base texture, roughly 12 MiB including full mip chain; actual padded/packed/compressed allocation and multiple channels differ. Record real GPU memory when available. Never infer performance from triangles or byte estimates.

## Deterministic ring prototype math only

Run with Node.js: `node --test ring-lod.test.mjs` in this folder. The small original example returns two angular neighboring indices and weights for a horizontal ring and a projected-size LOD decision with hysteresis. It does not bake textures, render a shader, handle arbitrary camera elevation, solve depth, or measure FPS. Use it as a correctness reference for one constrained camera setup, not production material code.

- Derive camera direction in asset-local space (honor instance rotation), use `atan2(z,x)`, align your specimen's zero-view definition. Captures at k×2π/N. At a seam, last and first weights still sum to one.
- Blend properly in the renderer; use mip-safe gutters/arrays, linear data, depth/parallax if necessary, and correct shadow fallback. For a camera below/above the supported ring elevation, use a mesh or a validated spherical atlas.
- Projected height threshold is in rendered pixels; do not use nominal physical distance alone. The example keeps the previous state in a dead band; thresholds require visual testing. Transition blending/render choices remain engine-specific.

## Runtime acceptance record (not checked by math tests)

| Case | Criterion | Status before experiment |
| --- | --- | --- |
| A01 | Orbit through 0°, 360°, and all neighboring cells; no visible seam or unacceptable silhouette/ghosting | Not checked |
| A02 | Near/far sweeps plus oscillation around thresholds; transition stable and collision/selection unchanged | Not checked |
| A03 | Fixed FOV, same viewport, scene, counts and lights; repeat A/B/C/D, compare p50/p95/p99 frame time, CPU/GPU, calls and triangles | Not checked |
| A04 | Memory/residency, cold load, bake duration, overdraw, alpha/shadow and color match; unsupported view/missing assets fall back | Not checked |
| A05 | Actual gameplay and target-device thermal sustained run at owner-approved budget, with real frame timings and qualitative review | Not checked |

Record measured evidence and baseline settings per case. For a livestream check receiver pacing and unique frames independently, only with authorization. An offline math test does not demonstrate rendering, visual fidelity or target FPS.

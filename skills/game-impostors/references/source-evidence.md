# Source evidence

Checked 2026-12-28. This is an independently authored technique guide, not the creator's source code or an endorsement.

| Source | Observation and locator | Limit |
| --- | --- | --- |
| [Melenitas Dev short](https://www.youtube.com/shorts/aeCb1GAtgqw) (published 2026-11-26) | YouTube oEmbed identified the creator/title; public watch-page description described replacing a large number of 150k-triangle trees with 144 angular tree captures blended by shader and reported a change from under 10 to above 150 FPS. | Playback and captions were blocked by YouTube sign-in; no verified timestamps, visuals, shader code or measured claim. This is a sponsored description; no Qoder subscription or use is required. |
| [Epic Games Impostor Baker](https://dev.epicgames.com/documentation/en-us/unreal-engine/impostor-baker-plugin-in-unreal-engine) | Sections on impostor types, comparison with billboards and bake settings: angular frame interpolation, view domain, mesh vs pixel costs, maps, silhouette, depths and resolutions. | Documents Epic's own implementation, not the short's exact technique. Reference only; no Unreal dependency. |
| [Unity Pixyz impostors](https://docs.unity3d.com/ja/Packages/com.unity.industry.toolkit%403.0/manual/create-impostors.html) | Overview describes multi-direction material maps of distant geometry applied to simple geometry, fading and possible depth-based shadows. | Engine-specific documentation corroborates technique; no Pixyz dependency or purchase. |
| [Three.js InstancedMesh](https://threejs.org/docs/pages/InstancedMesh.html) and [WebGLRenderer](https://threejs.org/docs/pages/WebGLRenderer) | Existing rendering primitives and instrumentation for a web implementation, including draw calls and triangles. | Verify installed Three.js version, backend and actual statistics; these references do not establish an implementation in a target project. |

Source-derived practice: use a directional atlas of an object for far LOD and blend adjacent views. HStack additions: projected-size selection, hysteresis, asset provenance, memory constraints, color-space and seam checks, independent tests, preserved physics and matched runtime benchmarks. Do not promise any universal speedup or attribute these additions to the creator.

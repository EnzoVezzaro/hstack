# Agent Sprite Forge — optional gaming workflow

Source: [GitTrend reel](https://www.instagram.com/reel/DhbN0ycBzqC/) (read its caption), then [upstream v1.0.0](https://github.com/0x0funky/agent-sprite-forge/tree/5375f7d274acc40ef20638d9bcc9777dc6eba599). Reviewed upstream README and the five skill contracts on 2026-12-27. License MIT for tool code; art, references and provider output rights are separate.

- One approved image character, action-by-action motion, deterministic key/slice/register/loop/timing/palette/QA/packaging.
- Pixel-art workflows include grid recovery, identity-preserving repaint of broken animation frames and a shared palette. Validate at native game size.
- Maps combine layout/collision/reachability and layered art, exports to Tiled, Godot, LDtk. HTML demos are not engine integration.
- Media routes can use configured paid APIs or signed-in CLIs (Codex/Antigravity/Grok). Explicitly choose a permitted route; do not assume a configured key authorizes charges, auto fallback, private uploads or subscription usage. No local inference models by default.
- Python 3.10+, NumPy, Pillow, SciPy for offline pipelines; video work may need FFmpeg. Blender 4.2+ is needed for optional depth-baked side-view/HD-2D examples, not for core sprite processing. Avoid those optional dependencies unless project needs them and owner approves. Do not install global dependencies from a skill.
- Upstream reported browser demos on a Windows RTX 4090; no portability or native engine performance guarantee. Price examples use existing subscriptions, not universally free production. Pin the exact commit, inspect source and dependencies, execute in isolated scratch with non-secret inputs, and record real evidence. Never inherit its provider-routing decisions as authorization.
- Adoption ladder: existing art → deterministic packaging and QA → approved image still → approved motion → actual game integration. Use a cheap/free worker for mechanical tasks, stronger independent review for identity, history, aesthetics, runtime and approval.

[Source skill list](https://github.com/0x0funky/agent-sprite-forge/tree/5375f7d274acc40ef20638d9bcc9777dc6eba599/skills). This is an integration guide, not an installed plugin nor a claim the generated full game examples are suitable for the target game.

The v1.0.0 annotated tag object is `508103db2b340b2cda0de3bd2b198d0e9f233b7e`; its actual checked-out commit is `5375f7d274acc40ef20638d9bcc9777dc6eba599`. Initial Quisqueya pilot packaged five existing Solange frames without regeneration (0.32 s, 0 warnings; exact byte-preserved PNGs); an in-game acceptance check is still required to admit new assets. Do not mistake packaging proof for new AI artwork.

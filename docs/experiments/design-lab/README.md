# Design-lab pilot: a Kitty-style cartridge

**Question:** Can we keep a playful cartridge tilt without making the controls depend on hover? [Meng To's interaction review](https://github.com/MengTo/Skills/blob/ce62413effcfca620acaa36b983bb97732c562b8/agent-skills/3d/interactive-topography/SKILL.md) inspired the fallback test; the code and artwork are original to this fixture.

This is an isolated HTML fixture with a fake game and simulated launch status. The baseline is intentionally hover-only. It is **not** Kitty's current UI and is not a benchmark comparing HSTACK model runs. Nothing here loads a ROM or changes Kitty.

## Reproduce

Run from the repository root:

```sh
python3 -m http.server 18791 --bind 127.0.0.1 --directory docs/experiments/design-lab
```

In Ego Lite, compare `http://127.0.0.1:18791/?mode=hover-only` and `http://127.0.0.1:18791/?mode=lab`. Start each path on a fresh page. On desktop, use a pointer to hover then try the controls; separately, move the pointer outside and use Tab and Enter to reveal and launch. At phone width with touch enabled, open the controls, tap Preview launch, and check the status. Repeat on the lab with reduced motion enabled: the controls should still work and the cartridge should stay still. Stop only the test server you started.

## Observed on HSTACK v6.0.1

Ego Lite 2.2.1 on macOS, 1280×820 desktop and 390×844 Chromium touch emulation. Ten browser assertions matched their expected outcomes on the final fixture.

| Check | Hover-only baseline | Experimental disclosure |
| --- | --- | --- |
| Desktop pointer | Hover revealed actions | Hover tilted the cartridge; the disclosure and launch worked with clicks |
| Keyboard, pointer outside card | No focusable way to reach the actions | Tab reached a visibly focused disclosure; Enter and Tab reached launch |
| Phone-width touch | No visible action or disclosure before hovering | Taps opened controls and triggered preview; no horizontal scroll |
| Reduced motion | No tilt in baseline | No tilt; disclosure and launch still worked |

[Desktop with keyboard focus](desktop-lab.png) · [Touch result](phone-lab.png)

**Decision:** Keep the optional comparison workflow in `ui-design`. It exposed keyboard and touch failures in the hover-only mock without losing the pointer effect. Do not ship the cartridge to Kitty from this test. Discoverability with real users, frame timing, physical phone behavior, and native Kitty integration were not measured.

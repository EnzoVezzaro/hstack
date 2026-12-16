---
name: visual-test
description: "Use when a running web app or native desktop app needs a person-style visual pass. Drives a website in Ego Lite or a native window through computer use, follows the main flows, screenshots."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer5"
---

# Visual test · browser or desktop

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V6 roles](references/hstack-v6.md), [model routing](references/model-routing.md). Links to other H Stack skills are **optional companions**, not installed with this skill.

## Purpose

One pass over the real screen, on the platform the app actually runs on. Choose the mode before you start: a browser mode for websites and a desktop mode for native windows. The two modes are not interchangeable, and neither one proves anything from a source diff.

## HStack V6 role

Layer 5 (Ego Lite or computer use) operates the app; Layer 3 decides what counts as a failure. See [hstack-v6.md](references/hstack-v6.md).

**Model tier:** T0 drives the app; T2 judges unclear failures. See [model-routing.md](references/model-routing.md).

## Choose the mode

- **Browser (Ego Lite):** the target is a website or web app. Load the `ego-browser` skill.
- **Desktop (computer use):** the target is a native Mac app, an Electron or Tauri build, the ChatGPT or Claude desktop app, or any window a browser tool cannot reach.

If the target could be reached through a CLI, an API, logs, or the app's own test runner, do that first. Use a real screen only for what those cannot show.

## Mode: browser (Ego Lite)

1. Start from a running app. If none is running, use `run-local` first. A server started by `run-local` for this pass is caller-owned: it must stay up through your browser work. Do not stop it mid-pass; when this visual-test workflow finishes, stop only the exact PID it started and recorded, and only if no other watcher still needs it. Never stop a server you did not start.
2. Load the `ego-browser` skill and open the app in Ego Lite. Use the user's logged-in sessions only when the task needs them.
3. Follow each main flow as a user would: click, type, navigate. Note every step that fails or looks wrong.
4. Take a screenshot at each failure and at the final state.
5. Repeat only when a failure is ambiguous, intermittent, or the requested test requires it. Do not repeat an uncertain external side effect.

## Mode: desktop (computer use)

1. Pick the tool that is available: `orca-computer-use` (`orca computer`) inside Orca, Codex Computer Use from Codex, or computer use in the Claude desktop app. Check which one is running before starting.
2. Select the exact build under test. Isolate it or report the obstacle; do not close user-owned running copies without authorization.
3. Follow each main flow as a person would: open, click, type, use menus and dialogs. Read the accessibility tree where the tool offers it.
4. Capture screenshots needed to show failure or final state. Repeat only for ambiguous or intermittent failures, or when the requested test requires it.
5. Do not enter passwords, payment details, or change system settings unless the user asked for that step.

## Report

Flows tested, pass or fail per flow, screenshots of failures, exact steps to reproduce each one, and the mode and platform used. Do not fix code here; hand failures to `verify-and-fix`.

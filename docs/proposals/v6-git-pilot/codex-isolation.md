# Native Codex isolation and paired-run admission

The 58/68 historical observations remain exploratory. The v5 attempt in `ui-design` read host-global skills and the runner stopped. These results are not eligible as resume input. Nothing in this runner changes those results, the main branch, the installed Codex home, or Orca.

## Offline check first

On a Mac with the native Codex CLI and macOS command-line tools:

```sh
python3 scripts/benchmark/codex_pairs.py preflight
```

The positive and negative controls run through Codex's own named permission profile. The probe must read and write its own fixture but cannot read a synthetic outside fixture, sibling arm, or private runtime marker, write outside the case, or connect to a real loopback listener. The renderer must show the expected task marker without an outside instruction marker or injected tool namespace. All gates run without model calls. A failed gate stops before checking authentication, creating a run folder, or requesting inference.

A known managed Codex configuration still adds external tool namespaces even with a fresh home. The runner blocks this instead of opting around managed policy. A clean authorized native execution environment is a prerequisite. A standalone file/shell test outside Codex is not evidence that Codex passes the gate. Review organization requirements with the environment owner, not by bypassing controls.

## Bounded pilot and rerun

Once the preflight passes, use a separate, owner-authorized ChatGPT subscription login in a dedicated credential-only Codex home; don't copy material from the everyday Codex home. The root must be private (0700) and contain only the supported native login file and the operator marker `.hstack-auth-only`. It is not part of a fixture or result repository and the tool sandbox cannot read it. Do not use an API key or add a different model to clear the gate.

```sh
python3 scripts/benchmark/codex_pairs.py run --source /path/to/trusted-hstack-clone \
  --auth-home /path/to/private-dedicated-codex-home --out /path/to/new-pilot-results
```

The pilot runs the pinned v5/v6 `ui-design` and `feature-delivery` pairs with GPT-6 Luna, medium effort. The latter preserves the synthetic CLI's original list/add behavior and checks eight externally owned acceptance conditions under the same sandbox as the agent. Receipt classifications are automatic, not human rubric grades. Report time and tokens with unknown billed cost labeled as unknown.

Only a clean, matched pilot with passed deterministic checks can admit the full matrix. Give it a different fresh output folder and pass `--only all --verified-pilot /path/to/new-pilot-results`. The full matrix uses the identical pinned 68-scenario fixture, not the exploratory pilot's files. `--resume` applies only when a schema, model, runtime, fixture and code-matched manifest already exists; it preserves committed reports and moves only a partially written attempt aside. A reported boundary or infrastructure stop requires review and a fresh run, not deleting its receipt. Do not change pins to make a pilot pass.

Model/tool metadata in the real runner is held in memory, not exported to PR or saved as raw transcripts. The only durable reports contain outcome, static check identifiers, timestamps/duration or usage counters and manifest identity. Inspect candidate edits under the sandbox rather than running generated code on the host.

## Live Orca remains a separate pilot

This gate does not run Orca agents or prove cross-PR coordination. For that, use the protocol's synthetic conflict and no-conflict control in an authorized Orca run; record ownership, refusal before any conflicting write, clean rebase on recovery, merged acceptance result and cleanup receipt. Do not reuse the old score to claim an Orca result.

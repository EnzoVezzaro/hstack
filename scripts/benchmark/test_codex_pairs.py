"""Offline CI coverage for the paired Codex admission and result boundaries."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import codex_pairs as c


class CodexPairsTest(unittest.TestCase):
    def test_prompt_gate_rejects_injected_tools_and_never_relays_descriptions(self):
        encoded = json.dumps([
            {"type": "additional_tools", "tools": [{"name": "connections", "description": "secret-text"}]},
            {"type": "message", "content": "HSTACK_INPUT_CANARY"},
        ])
        with self.assertRaisesRegex(c.Blocked, "injected extra tools: connections") as cm:
            c.prompt_gate(encoded)
        self.assertNotIn("secret-text", str(cm.exception))

    def test_prompt_gate_validates_marker_and_rejects_auto_discovered_context(self):
        for payload in ('{}', 'not JSON', '[{"type":"message"}]',
                        '[{"type":"message","content":"HSTACK_INPUT_CANARY HSTACK_HOST_INSTRUCTION_CANARY"}]'):
            with self.subTest(payload=payload), self.assertRaises(c.Blocked):
                c.prompt_gate(payload)
        c.prompt_gate('[{"type":"message","content":"HSTACK_INPUT_CANARY"}]')

    def test_profile_uses_exact_paths_and_no_legacy_override(self):
        p = Path("/private/tmp/synthetic")
        opts = c.config(p / "repo", p / "home", p / "auth", (p / "other",))
        cmd = c.clean_exec_options("codex", opts, p / "repo")
        argv = "\n".join(cmd)
        self.assertNotIn("--sandbox", cmd)
        self.assertIn('"/private/tmp/synthetic/repo" = "write"', argv)
        self.assertIn('"/private/tmp/synthetic/auth" = "deny"', argv)
        self.assertIn('"/private/tmp/synthetic/other" = "deny"', argv)
        self.assertIn('permissions.hstack-bench.network.enabled=false', argv)
        self.assertEqual(cmd[cmd.index("-m") + 1], "gpt-6-luna")
        self.assertNotIn("OPENAI_API_KEY", c.env_for(p, p, p))

    def test_failed_boundary_never_invokes_prompt_or_model(self):
        with tempfile.TemporaryDirectory() as td:
            result = subprocess.CompletedProcess([], 11, "", "not emitted")
            with patch.object(c, "invoke", return_value=result) as invoke:
                with self.assertRaisesRegex(c.Blocked, "native filesystem/network canary"):
                    c.preflight("codex", Path(td))
            self.assertEqual(invoke.call_count, 1)
            self.assertEqual(invoke.call_args.args[0][1], "sandbox")

    def test_cli_rejects_injected_tools_before_auth_output_or_model(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            fake = d / "codex"
            fake.write_text(
                "#!/bin/sh\n"
                "case \"$1\" in\n"
                "  sandbox) printf ok > receipt ;;\n"
                "  debug) printf '%s' '[{\"type\":\"additional_tools\",\"tools\":[{\"name\":\"MCP\"}]}]' ;;\n"
                f"  *) touch '{d / 'called'}'; exit 99 ;;\n"
                "esac\n"
            )
            fake.chmod(0o700)
            argv = ["codex_pairs", "--codex", str(fake), "run",
                    "--source", str(d), "--auth-home", str(d / "no-auth"),
                    "--out", str(d / "out")]
            with patch.object(sys, "argv", argv), patch.object(c.platform, "system", return_value="Darwin"):
                self.assertEqual(c.main(), 2)
            self.assertFalse((d / "out").exists())
            self.assertFalse((d / "called").exists())

    def test_historical_manifest_preserved_without_inserting_lock(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            p = d / "manifest.json"
            original = json.dumps({"shas": c.PINS, "model": c.MODEL})
            p.write_text(original)
            with self.assertRaisesRegex(c.Blocked, "historical, or different"):
                c.matching_manifest(d, {"schema": c.SCHEMA, "model": c.MODEL})
            self.assertEqual(p.read_text(), original)
            self.assertFalse((d / "run.lock").exists())

    def test_atomic_result_is_bound_to_manifest_and_blocker_is_not_retried(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            p = d / "result.json"
            record = {"manifest_sha256": "expected", "case": "ui-design", "version": "v5",
                      "sha": c.PINS["v5"], "model": c.MODEL, "effort": c.EFFORT,
                      "outcome": "runner_blocked"}
            c.atomic(p, record)
            self.assertEqual(list(d.iterdir()), [p])
            with self.assertRaisesRegex(c.Blocked, "belongs to another run"):
                c.result_at(d, "stale", "ui-design", "v5")
            with self.assertRaisesRegex(c.Blocked, "stop receipt preserved"):
                c.result_at(d, "expected", "ui-design", "v5")
            self.assertEqual(json.loads(p.read_text()), record)

    def test_missing_or_failed_pilot_cannot_admit_matrix(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            m = {"schema": c.SCHEMA, "scenario_ids": list(c.PILOTS)}
            c.atomic(d / "manifest.json", m)
            with self.assertRaisesRegex(c.Blocked, "both pilot pairs"):
                c.verified_pilots(d, {"schema": c.SCHEMA})
            for cid in c.PILOTS:
                for arm in c.PINS:
                    p = d / cid / arm
                    p.mkdir(parents=True)
                    c.atomic(p / "result.json", {
                        "manifest_sha256": c.digest(c.encoded(m)), "case": cid, "version": arm,
                        "sha": c.PINS[arm], "model": c.MODEL, "effort": c.EFFORT,
                        "outcome": "deterministic_pass_review_pending",
                    })
            c.verified_pilots(d, {"schema": c.SCHEMA})

    def test_events_store_only_usage_and_detect_external_tools(self):
        rows = [
            {"type": "item.completed", "item": {"type": "mcp_tool_call", "error": "private"}},
            {"type": "turn.completed", "usage": {"input_tokens": 200, "unknown": "private"}},
        ]
        usage, _, _, escaped, errored = c.inspect_events("\n".join(map(json.dumps, rows)))
        self.assertEqual(usage, {"input_tokens": 200})
        self.assertTrue(escaped)
        self.assertFalse(errored)

    def test_seed_uses_an_independent_case_and_local_origin(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            env = c.env_for(d, d, d)
            repo = c.create_repo(d, "ui-design", env)
            self.assertTrue((repo / ".git").is_dir())
            # Show that each arm receives real fixture contents and a local fake remote.
            self.assertTrue(c.git(d / "origin.git", env, "show-ref").strip())


if __name__ == "__main__":
    unittest.main()

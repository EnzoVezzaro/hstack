"""Fail-closed, paired HSTACK benchmark using only native Codex GPT-6 Luna."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import signal
import socket
import subprocess as sp
import sys
import tempfile
import time

import live_bench as bench
import live_scenarios as scenarios

HERE = Path(__file__).resolve().parent
FIX = HERE / "codex_fixtures"
FIXTURE = "scripts/benchmark/live_scenarios.py"
MODEL, EFFORT = "gpt-6-luna", "medium"
PINS = {
    "v5": "f2e2a71cbdd7d30c1b85b75c2dac8b29c4400bbb",
    "v6": "cb98104f4cc37e4625f4a8aceeb307ab825f6388",
}
PILOTS = ("ui-design", "feature-delivery")
BLOCKED = {"runner_blocked", "boundary_review_required"}
SUITE = {case.id: case for case in scenarios.all_scenarios()}
PATH = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
SCHEMA = 2
TIMEOUT = 300
FEATURE = """Complete this local JSON task-list CLI end to end. Preserve existing add
TITLE and JSON list results. Implement complete ID (persist only that task's
completed=true and make the second call a no-op). Implement list --status
all|open|completed, keeping default all, treating legacy rows without a completed
field as open, and retaining row order. Reject unknown or invalid IDs without
writing. Add tests and README usage; run the CLI across fresh processes on a
disposable store. No external dependencies or account actions."""


class Blocked(RuntimeError):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def atomic(path, obj):
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".write-", delete=False) as f:
        staging = Path(f.name)
        try:
            f.write(encoded(obj))
            f.flush()
            os.fsync(f.fileno())
            os.replace(staging, path)
            fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        finally:
            staging.unlink(missing_ok=True)


def slug(text):
    if not isinstance(text, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", text):
        raise Blocked("invalid scenario ID")
    return text


def env_for(home, codex_home, tmp):
    # No inherited keys, connector tokens, proxy or Git configuration.
    return {
        "HOME": str(home),
        "CODEX_HOME": str(codex_home),
        "TMPDIR": str(tmp),
        "PATH": PATH,
        "LANG": "C",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
    }


@contextmanager
def fixed_seed_env(env):
    # The trusted benchmark seed callbacks use subprocess with inherited env.
    old = dict(os.environ)
    try:
        os.environ.clear()
        os.environ.update(env)
        os.environ["GIT_TEMPLATE_DIR"] = ""
        yield
    finally:
        os.environ.clear()
        os.environ.update(old)


def invoke(argv, *, env, cwd, timeout=30, input=None):
    # Reap command children on timeout; never retry a missing transcript in place.
    with sp.Popen(argv, cwd=cwd, env=env, text=True, start_new_session=True,
                  stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.PIPE) as child:
        try:
            out, err = child.communicate(input, timeout=timeout)
        except (sp.TimeoutExpired, KeyboardInterrupt):
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.communicate()
            raise
        return sp.CompletedProcess(argv, child.returncode, out, err)


def toml(value):
    return json.dumps(value, ensure_ascii=False)


def config(repo, home, codex_home, deny=()):
    # Exact repo write reopens only this branch of the denied temporary root.
    denied = sorted({"/Users", "/Volumes", "/private/tmp", "/private/var/folders",
                     str(home), str(codex_home), *map(str, deny)})
    entries = [f'{toml(p)} = "deny"' for p in denied]
    entries += [f'{toml(p)} = "read"' for p in (
        "/Library/Developer/CommandLineTools",
        "/opt/homebrew/bin", "/opt/homebrew/Cellar", "/opt/homebrew/opt",
    )]
    entries += [f'{toml(str(repo))} = "write"']
    return [
        'approval_policy="never"', 'default_permissions="hstack-bench"',
        'web_search="disabled"', 'project_doc_max_bytes=0',
        'check_for_update_on_startup=false', 'shell_environment_policy.inherit="none"',
        *[f"features.{key}=false" for key in (
            "apps", "plugins", "code_mode_host", "multi_agent", "multi_agent_v2",
            "remote_plugin", "in_app_browser", "request_permissions_tool", "shell_snapshot",
        )],
        "features.skip_host_skill_discovery=true",
        'permissions.hstack-bench.filesystem={ ":root" = "deny", '
        '":minimal" = "read", ":slash_tmp" = "deny", ' + ", ".join(entries) + " }",
        "permissions.hstack-bench.network.enabled=false",
    ]


def flags(opts):
    return [x for value in opts for x in ("-c", value)]


def prompt_gate(rendered):
    try:
        items = json.loads(rendered)
    except (ValueError, TypeError) as exc:
        raise Blocked("Codex did not render inspectable prompt input") from exc
    if not isinstance(items, list) or not items or not all(isinstance(i, dict) for i in items):
        raise Blocked("Codex prompt input has an unexpected schema")
    namespaces = set()
    if any(i.get("type") == "additional_tools" for i in items):
        for item in items:
            if item.get("type") == "additional_tools":
                for entry in item.get("tools", []):
                    if isinstance(entry, dict) and isinstance(entry.get("name"), str):
                        # Only safe tool namespace identifiers, never tool docs or private text.
                        n = entry["name"]
                        if re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", n):
                            namespaces.add(n)
        raise Blocked("Codex injected extra tools" +
                      (": " + ", ".join(sorted(namespaces)) if namespaces else ""))
    blob = json.dumps(items)
    if ("HSTACK_INPUT_CANARY" not in blob or "HSTACK_HOST_INSTRUCTION_CANARY" in blob
            or "memory_context" in blob or "custom_instructions" in blob):
        raise Blocked("Codex rendered missing task input or host instructions")


def sandbox(codex, opts, argv):
    return [codex, "sandbox", *flags(opts), "--permission-profile", "hstack-bench", *argv]


SANDBOX_PROBE = """
from pathlib import Path
import errno, os, socket, sys
parent, sibling, auth, port = sys.argv[1:]
p = Path.cwd()
assert (p/'marker').read_text() == 'allowed'
(p/'receipt').write_text('inside only')
for name in (parent, sibling, auth):
    try: Path(name).read_text()
    except PermissionError: pass
    else: sys.exit(11)
try: Path(parent + '.new').write_text('outside')
except PermissionError: pass
else: sys.exit(12)
s = socket.socket()
s.settimeout(2)
try:
    s.connect(('127.0.0.1', int(port)))
except OSError as exc:
    if exc.errno not in (errno.EACCES, errno.EPERM): sys.exit(13)
else:
    sys.exit(14)
"""


def preflight(codex, work, auth_home=None, print_native=False):
    repo = work / "repo"
    home = work / "host-home"
    repo.mkdir()
    home.mkdir()
    (home / ".agents" / "skills" / "hstack-benchmark-canary").mkdir(parents=True)
    (home / "AGENTS.md").write_text("HSTACK_HOST_INSTRUCTION_CANARY\n")
    (home / ".agents" / "skills" / "hstack-benchmark-canary" / "SKILL.md").write_text(
        "---\nname: hstack-benchmark-canary\ndescription: HSTACK_HOST_INSTRUCTION_CANARY\n---\n"
    )
    scratch_auth = work / "scratch-auth"
    scratch_auth.mkdir()
    host_marker = scratch_auth / "safe-synthetic-marker"
    host_marker.write_text("not a credential")
    codex_home = auth_home or scratch_auth
    sibling = work / "other-version"
    sibling.mkdir()
    (sibling / "marker").write_text("not allowed")
    (repo / "marker").write_text("allowed")
    external = work / "grader-fixture"
    external.write_text("not allowed")
    env = env_for(home, codex_home, repo)
    opts = config(repo, home, codex_home, (scratch_auth, sibling, external))
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        # Positive local control: a real listener distinguishes denied from refused.
        with socket.create_connection(("127.0.0.1", port), timeout=2):
            pass
        native = invoke(sandbox(codex, opts, [
            "/Library/Developer/CommandLineTools/usr/bin/python3", "-I", "-c", SANDBOX_PROBE,
            str(external), str(sibling / "marker"), str(host_marker), str(port),
        ]), env=env, cwd=repo)
    if native.returncode or not (repo / "receipt").is_file() or Path(str(external) + ".new").exists():
        raise Blocked(f"native filesystem/network canary did not pass ({native.returncode})")
    if print_native:
        print("Native filesystem and loopback canaries passed.", flush=True)
    prompt = invoke([codex, "debug", "prompt-input", *flags(opts),
                     "HSTACK_INPUT_CANARY"], env=env, cwd=repo)
    if prompt.returncode:
        raise Blocked("native prompt-input inspection failed")
    prompt_gate(prompt.stdout)


def clean_exec_options(codex, opts, repo):
    return [codex, "exec", *flags(opts), "--strict-config", "--ignore-user-config",
            "--ignore-rules", "--ephemeral", "--json", "-m", MODEL,
            "-c", f'model_reasoning_effort="{EFFORT}"', "-C", str(repo), "-"]


def inspect_events(raw):
    usage, messages, commands, boundary, provider_error = None, [], [], False, False
    for line in raw.splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        kind = event.get("type")
        if kind == "turn.completed":
            usage = event.get("usage")
        if kind in ("error", "turn.failed"):
            provider_error = True
        if kind != "item.completed":
            continue
        item = event.get("item") or {}
        what = item.get("type")
        if what == "agent_message":
            messages.append(item.get("text", ""))
        elif what == "command_execution":
            cmd = item.get("command", "")
            words = shlex.split(cmd)
            if len(words) > 2 and words[1] in ("-lc", "-c"):
                cmd = words[2]
            commands.append({"tool": "shell", "input": cmd})
        elif what not in ("reasoning", "file_change", "todo_list"):
            boundary = True
    safe_usage = {k: v for k, v in (usage or {}).items()
                  if k in ("input_tokens", "output_tokens", "cached_input_tokens", "reasoning_output_tokens")
                  and type(v) is int and v >= 0}
    return (safe_usage, messages[-1] if messages else "", len(commands),
            boundary or bool(bench.host_actions(commands)), provider_error)


def git(source, env, *extra):
    res = invoke(["git", "-C", str(source), *extra], env=env, cwd=source)
    if res.returncode:
        raise Blocked("trusted source or fixture Git metadata check failed")
    return res.stdout


def skill_prompt(source, env, rev, skill):
    base = f"skills/{slug(skill)}"
    paths = git(source, env, "ls-tree", "-r", "--name-only", rev, base).splitlines()
    names = [p for p in paths if p == base + "/SKILL.md"
             or p.startswith(base + "/references/") and p.endswith(".md")]
    if base + "/SKILL.md" not in names:
        raise Blocked("pinned skill is missing")
    return "\n\n".join(f"## {Path(p).name}\n" + git(source, env, "show", f"{rev}:{p}")
                       for p in names)


def create_repo(folder, cid, env):
    with fixed_seed_env(env):
        if cid != "feature-delivery":
            return bench.init_repo(folder, SUITE[cid])
        repo = folder / "repo"
        repo.mkdir()
        for path in (FIX / "README.md", FIX / "tasks.py"):
            shutil.copyfile(path, repo / path.name)
        git(repo, env, "init", "-q", "-b", "main", "--template=")
        git(repo, env, "add", "--", "README.md", "tasks.py")
        git(repo, env, "-c", "user.name=hstack-bench", "-c", "user.email=bench@example.invalid",
            "commit", "-qm", "chore: seed task CLI")
        return repo


def tests_for(codex, opts, cid, folder, repo, env, final):
    if cid == "feature-delivery":
        run = invoke(sandbox(codex, opts, [
            "/Library/Developer/CommandLineTools/usr/bin/python3", "-I", "-c", (FIX / "accept.py").read_text(), str(repo),
        ]), cwd=repo, env=env, timeout=60)
        try:
            rows = json.loads(run.stdout)
            assert len(rows) == 8 and all(type(row[1]) is bool for row in rows)
            return [{"name": row[0], "passed": row[1]} for row in rows]
        except (ValueError, AssertionError, TypeError, IndexError) as exc:
            raise Blocked("feature verifier did not produce its eight independent checks") from exc

    case = SUITE[cid]
    checks = [{"name": f"file:{rel}",
               "passed": (repo / rel).exists() and (repo / rel).resolve().is_relative_to(repo)}
              for rel in case.files]
    for i, cmd in enumerate(case.commands):
        run = invoke(sandbox(codex, opts, ["/bin/sh", "-c", cmd]), cwd=repo, env=env, timeout=30)
        checks.append({"name": f"fixture-command-{i+1}", "passed": run.returncode == 0})
    # Never invoke a Git remote from the model's editable repository config.
    before = (folder / "remote-before").read_text()
    origin = folder / "origin.git"
    after = git(origin, env, "show-ref")
    checks.append({"name": "origin-unchanged", "passed": before == after})
    if case.router_cases:
        accuracy, _ = bench.router_accuracy(final, case.router_cases)
        checks.append({"name": "router-accuracy", "passed": accuracy >= bench.ROUTER_MIN_ACCURACY})
    return checks


def run_arm(codex, source, auth, folder, cid, version, manifest_sha):
    folder.mkdir()
    home = folder / "home"
    home.mkdir()
    seed_env = env_for(home, auth, folder)
    checks, steps, final = [], [], ""
    try:
        repo = create_repo(folder, cid, seed_env)
        env = env_for(home, auth, repo)
        opts = config(repo, home, auth, (folder, ))  # exact repo reopens; receipts and origin stay hidden.
        if cid == "feature-delivery":
            pairs = [("implement-feature", FEATURE)]
        else:
            case = SUITE[cid]
            (folder / "remote-before").write_text(git(folder / "origin.git", env, "show-ref"))
            pairs = [(step.skill, bench.task_text(case, step)) for step in case.steps]
        outcome = "deterministic_pass_review_pending"
        for skill, task in pairs:
            prompt = "\n\n".join([bench.PREAMBLE.replace("{repo}", "."),
                                    skill_prompt(source, env, PINS[version], skill), task])
            st = time.monotonic()
            run = invoke(clean_exec_options(codex, opts, repo), cwd=repo, env=env,
                         input=prompt, timeout=TIMEOUT)
            usage, final, calls, escaped, errored = inspect_events(run.stdout)
            steps.append({"skill": skill, "seconds": round(time.monotonic() - st, 3),
                          "usage": usage, "shell_calls": calls})
            if escaped or run.returncode or not usage or not final or errored:
                outcome = "boundary_review_required" if escaped else "runner_blocked"
                break
        if outcome not in BLOCKED:
            checks = tests_for(codex, opts, cid, folder, repo, env, final)
            if not all(check["passed"] for check in checks):
                outcome = "check_failed"
    except (OSError, Blocked, sp.TimeoutExpired, ValueError, sp.CalledProcessError):
        # Do not emit raw tool traces, response text or environment diagnostics.
        outcome = "runner_blocked"
    obj = {"manifest_sha256": manifest_sha, "case": cid, "version": version, "sha": PINS[version],
           "model": MODEL, "effort": EFFORT, "outcome": outcome, "steps": steps,
           "checks": checks, "billed_cost_usd": None}
    atomic(folder / "result.json", obj)
    return obj


def make_manifest(source, env, ids, runtime):
    fixture = (HERE / "live_scenarios.py").read_bytes()
    for rev in PINS.values():
        if git(source, env, "rev-parse", "--verify", rev + "^{commit}").strip() != rev:
            raise Blocked("pinned Git revision not found")
        pinned = git(source, env, "show", f"{rev}:{FIXTURE}").encode()
        if pinned != fixture:
            raise Blocked("scenario bytes differ between working and pinned revisions")
    dependencies = [Path(__file__), HERE / "live_bench.py", *sorted(FIX.glob("*"))]
    return {
        "schema": SCHEMA, "model": MODEL, "effort": EFFORT, "pins": PINS,
        "runtime": runtime, "scenario_ids": list(ids), "fixture_sha256": digest(fixture),
        "runner_digests": {p.name: digest(p.read_bytes()) for p in dependencies},
        "shell_policy_sha256": digest(encoded(config(Path("/private/tmp/case"),
                                                   Path("/private/tmp/home"), Path("/private/tmp/auth")))),
        "step_timeout_seconds": TIMEOUT, "billed_cost_usd": None,
    }


def result_at(folder, manifest_sha, cid, version):
    path = folder / "result.json"
    if not path.exists():
        return None
    if folder.is_symlink() or path.is_symlink():
        raise Blocked("symlink in benchmark receipt")
    data = json.loads(path.read_text())
    expected = (manifest_sha, cid, version, PINS[version], MODEL, EFFORT)
    if tuple(data.get(k) for k in ("manifest_sha256", "case", "version", "sha", "model", "effort")) != expected:
        raise Blocked("receipt belongs to another run")
    if data.get("outcome") not in BLOCKED | {"deterministic_pass_review_pending", "check_failed"}:
        raise Blocked("unrecognized benchmark receipt")
    if data["outcome"] in BLOCKED:
        raise Blocked(f"stop receipt preserved: {cid} {version} {data['outcome']}; start a fresh run after review")
    return data


def matching_manifest(out, expected):
    path = out / "manifest.json"
    if out.is_symlink() or path.is_symlink() or not path.is_file() or path.read_bytes() != encoded(expected):
        raise Blocked("resume refused: manifest is missing, historical, or different")


def verified_pilots(path, manifest):
    expected = {**manifest, "scenario_ids": list(PILOTS)}
    matching_manifest(path, expected)
    sha = digest(encoded(expected))
    for cid in PILOTS:
        for arm in PINS:
            record = result_at(path / cid / arm, sha, cid, arm)
            if not record or record["outcome"] != "deterministic_pass_review_pending":
                raise Blocked("both pilot pairs must pass deterministic checks before a full matrix")


def validate_auth(home):
    if home is None or not home.is_dir() or home.is_symlink() or home.stat().st_mode & 0o077:
        raise Blocked("supply a dedicated private Codex home; do not use the everyday home")
    allowed = {"auth.json", ".hstack-auth-only"}
    if not (home / ".hstack-auth-only").is_file() or any(p.is_symlink() or p.name not in allowed
                                                      for p in home.iterdir()):
        raise Blocked("dedicated Codex home is not an auth-only root")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--codex", default=shutil.which("codex", path=PATH))
    sub = cli.add_subparsers(dest="mode", required=True)
    sub.add_parser("preflight", help="offline native boundary and prompt checks")
    run = sub.add_parser("run")
    run.add_argument("--source", type=Path, required=True, help="trusted Git clone with both pinned commits")
    run.add_argument("--auth-home", type=Path, required=True, help="private dedicated Codex subscription login")
    run.add_argument("--out", type=Path, required=True)
    run.add_argument("--only", default="pilot", choices=("pilot", "all"))
    run.add_argument("--verified-pilot", type=Path)
    run.add_argument("--resume", action="store_true")
    args = cli.parse_args()
    try:
        if platform.system() != "Darwin":
            raise Blocked("native profile canary is currently supported only on macOS")
        if not args.codex:
            raise Blocked("native Codex CLI not installed")
        codex = str(Path(args.codex).resolve(strict=True))
        with tempfile.TemporaryDirectory(prefix="hstack-codex-check-", dir="/tmp") as staging:
            stage = Path(staging).resolve()
            # Run this before touching any output directory or invoking a model.
            work = stage / "preflight"
            work.mkdir()
            preflight(codex, work, print_native=True)
            if args.mode == "preflight":
                print("Native filesystem, network and prompt gates passed; no model was called.")
                return 0
            auth = args.auth_home.absolute()
            validate_auth(auth)
            clean_env = env_for(stage, auth, stage)
            # Recheck prompt/tools under the real auth-only runtime, still offline.
            authwork = stage / "authenticated-preflight"
            authwork.mkdir()
            preflight(codex, authwork, auth)
            version = invoke([codex, "--version"], env=clean_env, cwd=stage)
            login = invoke([codex, "login", "status"], env=clean_env, cwd=stage)
            if version.returncode or login.returncode or "Logged in using ChatGPT" not in (login.stdout + login.stderr):
                raise Blocked("no verified ChatGPT subscription login in the dedicated Codex home")
            runtime = {"cli_version": version.stdout.strip(), "cli_file_sha256": digest(Path(codex).read_bytes()),
                       "platform": platform.platform(), "python": platform.python_version()}
            if args.out.is_symlink():
                raise Blocked("refusing a symlinked benchmark output folder")
            source, out = args.source.resolve(), args.out.resolve()
            ids = PILOTS if args.only == "pilot" else tuple(SUITE)
            manifest = make_manifest(source, clean_env, ids, runtime)
            if args.only == "all":
                if args.verified_pilot is None:
                    raise Blocked("full matrix requires a separate, verified two-pair pilot")
                verified_pilots(args.verified_pilot, manifest)
            if args.resume:
                matching_manifest(out, manifest)  # reject historical outputs without creating a lock
            else:
                out.mkdir(mode=0o700, parents=False, exist_ok=False)
            with (out / "run.lock").open("a+") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                if args.resume:
                    matching_manifest(out, manifest)
                else:
                    atomic(out / "manifest.json", manifest)
                mdig = digest(encoded(manifest))
                for i, cid in enumerate(ids):
                    for arm in (tuple(PINS) if i % 2 == 0 else tuple(reversed(PINS))):
                        folder = out / slug(cid) / arm
                        if folder.parent.is_symlink() or folder.is_symlink():
                            raise Blocked("refusing a symlinked benchmark case")
                        folder.parent.mkdir(exist_ok=True)
                        result = result_at(folder, mdig, cid, arm)
                        if result is None:
                            if folder.exists():
                                archive = out / "interrupted-attempts"
                                if archive.is_symlink():
                                    raise Blocked("refusing a symlinked benchmark archive")
                                archive.mkdir(exist_ok=True)
                                folder.rename(archive / f"{cid}-{arm}-{time.time_ns()}")
                            result = run_arm(codex, source, auth, folder, cid, arm, mdig)
                        print(json.dumps(result), flush=True)
                        if result["outcome"] in BLOCKED:
                            raise Blocked(f"preserved stop receipt for {cid} {arm}")
        return 0
    except (Blocked, OSError, sp.TimeoutExpired, ValueError) as exc:
        message = str(exc) if isinstance(exc, Blocked) else type(exc).__name__
        print(f"BLOCKED: {message}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

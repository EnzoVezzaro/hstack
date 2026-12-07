#!/usr/bin/env bash
# Stage, activate, inspect, or roll back the CEO Agent's scoped HSTACK v6 pack.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"
exec python3 - "$REPO" "$@" <<'PY'
import argparse
import ctypes
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

REPO = Path(sys.argv[1])
UPSTREAM = "EnzoVezzaro/hstack"
VISIBLE = "hstack-v6"
LEGACY = "hstack-v6-escalation-preflight"
MARKER = ".hstack-installation.json"
PACK = (
    "skills/hstack-v6",
    "scripts/orca-parallel",
    "scripts/orca-completion",
    "scripts/orca-escalation",
)
REVISION = re.compile(r"[0-9a-f]{40}\Z")
STABLE_TAG = re.compile(r"v6\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\Z")


def fail(message):
    raise ValueError(message)


def run(*args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def git(*args):
    return run("git", "-C", str(REPO), *args)


def gh_json(resource):
    return json.loads(run("gh", "api", "--hostname", "github.com", f"repos/{UPSTREAM}/{resource}"))


def exists(path):
    return path.exists() or path.is_symlink()


def ensure_dir(path, create=False):
    if not exists(path) and create:
        path.mkdir(mode=0o700)
    if path.is_symlink() or not path.is_dir():
        fail(f"Expected a real directory: {path.name}")


def regular(path):
    return path.is_file() and not path.is_symlink()


def read_json(path):
    if not regular(path):
        fail(f"Expected a managed file: {path.name}")
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    if exists(path) and not regular(path):
        fail(f"Refusing to overwrite an unmanaged path: {path.name}")
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def swap_directories(first, second):
    # Orca v1.4.294 discovers only real bot-local skill directories. Use an
    # atomic directory exchange; do not expose a symlink or remove a live pack.
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        swap = libc.renamex_np
        swap.argtypes = (ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint)
        status = swap(os.fsencode(first), os.fsencode(second), 2)  # RENAME_SWAP
    elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        swap = libc.renameat2
        swap.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
        status = swap(-100, os.fsencode(first), -100, os.fsencode(second), 2)  # AT_FDCWD, RENAME_EXCHANGE
    else:
        fail("This host does not support a verified atomic directory exchange")
    if status != 0:
        error = ctypes.get_errno()
        raise OSError(error, f"Atomic skill-directory exchange failed: {os.strerror(error)}")


def publish_skill(visible, directory, previous):
    manifest = verify_stage(directory)
    with tempfile.TemporaryDirectory(prefix=".hstack-swap.", dir=visible.parent) as tmp:
        pending = Path(tmp) / "pending"
        shutil.copytree(directory / "skill", pending)
        write_json(pending / MARKER, {"format": 1, "revision": directory.name})
        verify_payload(pending, manifest, installed=True)
        if previous is None:
            if exists(visible):
                fail("The visible skill path appeared during activation; leaving it untouched")
            os.rename(pending, visible)
        else:
            swap_directories(pending, visible)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def verify_release(revision, tag):
    if not STABLE_TAG.fullmatch(tag):
        fail("Activation requires a stable v6 tag (v6.MINOR.PATCH)")
    release = gh_json(f"releases/tags/{tag}")
    resolved = gh_json(f"commits/{tag}")
    official = f"https://github.com/{UPSTREAM}/releases/tag/{tag}"
    if (
        release.get("tag_name") != tag
        or release.get("draft") is not False
        or release.get("prerelease") is not False
        or not release.get("published_at")
        or str(release.get("html_url", "")).casefold() != official.casefold()
        or resolved.get("sha") != revision
    ):
        fail("Official stable release is not published at the requested revision")
    return {
        "tag": tag,
        "revision": revision,
        "release_url": release["html_url"],
        "published_at": release["published_at"],
    }


def tree_files(revision):
    # Select a closed allowlist of versioned paths. Never copy untracked files,
    # worktree metadata, local bot instructions, credentials, or whole repositories.
    files = {}
    for record in git("ls-tree", "-rz", revision, "--", *PACK).split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        mode, typ, object_id = metadata.decode("ascii").split()
        path = raw_path.decode("utf-8")
        parts = path.split("/")
        if typ != "blob" or mode not in {"100644", "100755"} or any(
            p.startswith(".") or not re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]*", p) for p in parts
        ):
            fail("The staged release contains an unsupported entry")
        if path.startswith(PACK[0] + "/"):
            destination = path[len(PACK[0]) + 1 :]
            if destination.startswith("runtime/"):
                fail("The skill and runtime package paths collide")
        elif any(path.startswith(p + "/") for p in PACK[1:]):
            destination = "runtime/" + path.split("/", 1)[1]
        else:
            fail("File outside the CEO package allowlist")
        if destination in files:
            fail("Duplicate CEO package file")
        files[destination] = (git("cat-file", "blob", object_id), mode)
    required = {
        "SKILL.md",
        "references/hstack-v6.md",
        "references/skill-contract.md",
        "references/model-routing.md",
        "runtime/orca-escalation/check.py",
        "runtime/orca-completion/check.py",
    }
    if not required.issubset(files) or not any(
        name.startswith("runtime/orca-parallel/") and name.endswith(".py") for name in files
    ):
        fail("The requested commit lacks the complete HSTACK v6 CEO pack")
    return files


def staged_manifest(revision, files):
    return {
        "format": 1,
        "revision": revision,
        "files": {name: digest(blob) for name, (blob, _) in sorted(files.items())},
    }


def verify_payload(payload, manifest, installed=False):
    ensure_dir(payload)
    actual = {}
    for path in payload.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            fail("Unexpected file type in the CEO pack")
        if path.is_file():
            relative = path.relative_to(payload).as_posix()
            if installed and relative == MARKER:
                continue
            actual[relative] = digest(path.read_bytes())
    if actual != manifest["files"]:
        fail("CEO package checksums do not match")


def verify_stage(directory, expected=None):
    ensure_dir(directory)
    manifest = read_json(directory / "manifest.json")
    if (
        manifest.get("format") != 1
        or manifest.get("revision") != directory.name
        or not isinstance(manifest.get("files"), dict)
        or (expected is not None and manifest != expected)
    ):
        fail("Staged package manifest does not match the selected revision")
    verify_payload(directory / "skill", manifest)
    return manifest


def check_clean_revision(revision):
    actual = git("rev-parse", "HEAD").decode().strip()
    if revision != actual or git("status", "--porcelain=v1", "--untracked-files=all").strip():
        fail("Use a clean checkout at the requested full commit")


def current_skill(visible, releases):
    if not exists(visible):
        return None
    ensure_dir(visible)
    if not regular(visible / MARKER):
        fail("The active skill directory is unmanaged; nothing changed")
    marker = read_json(visible / MARKER)
    revision = marker.get("revision")
    if not isinstance(revision, str) or not REVISION.fullmatch(revision) or marker.get("format") != 1:
        fail("The active skill directory is unmanaged; nothing changed")
    manifest = verify_stage(releases / revision)
    verify_payload(visible, manifest, installed=True)
    return revision


def stored_release(directory):
    receipt = read_json(directory / "published.json")
    tag = receipt.get("tag")
    if (
        not isinstance(tag, str)
        or not STABLE_TAG.fullmatch(tag)
        or receipt.get("revision") != directory.name
        or str(receipt.get("release_url", "")).casefold()
        != f"https://github.com/{UPSTREAM}/releases/tag/{tag}".casefold()
        or not receipt.get("published_at")
    ):
        fail("Missing or invalid prior published-release receipt")
    return receipt


def execute(args):
    raw_home = Path(args.ceo_home)
    if not raw_home.is_absolute() or raw_home.name != "ceo-agent" or raw_home.is_symlink():
        fail("Pass an explicit absolute CEO bot directory named ceo-agent")
    home = raw_home.resolve(strict=True)
    skills = home / "skills"
    ensure_dir(skills)
    root = home / ".hstack-v6"
    releases = root / "releases"
    legacy_dir = root / "legacy"
    legacy = skills / LEGACY
    legacy_backup = legacy_dir / LEGACY
    pointer = skills / VISIBLE
    transition = root / "previous.json"

    if args.action == "status" and not exists(root):
        current_skill(pointer, releases)
        return {"active": False, "legacy_in_skills": exists(legacy)}
    for directory in (root, releases, legacy_dir):
        ensure_dir(directory, create=args.action == "stage")

    lock_path = root / "lock"
    flags = os.O_NOFOLLOW | os.O_CLOEXEC
    if args.action == "status":
        if not exists(lock_path):
            fail("No managed install lock is present")
        flags |= os.O_RDONLY
    else:
        flags |= os.O_CREAT | os.O_RDWR
    with os.fdopen(os.open(lock_path, flags, 0o600), "rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH if args.action == "status" else fcntl.LOCK_EX)
        previous = current_skill(pointer, releases)
        if args.action == "status":
            result = {"active": previous is not None, "legacy_in_skills": exists(legacy),
                      "legacy_archived": exists(legacy_backup)}
            if previous:
                verify_stage(releases / previous)
                result.update(stored_release(releases / previous))
            return result

        if args.action == "rollback":
            record = read_json(transition)
            prior = record.get("prior")
            if previous is None or record.get("active") != previous:
                fail("No verified rollback for the current managed skill")
            if prior is not None:
                if not isinstance(prior, str) or not REVISION.fullmatch(prior) or prior == previous:
                    fail("Invalid previous release revision")
                verify_stage(releases / prior)
                stored_release(releases / prior)
                publish_skill(pointer, releases / prior, previous)
            else:
                restore_legacy = record.get("archived_legacy") is True
                if restore_legacy:
                    ensure_dir(legacy_backup)
                    if exists(legacy):
                        fail("Legacy skill path is occupied; rollback left unchanged")
                # The inactive release stays staged. Restore the former setup
                # without unlinking or recursively removing any user skill.
                with tempfile.TemporaryDirectory(prefix=".hstack-rollback.", dir=skills) as tmp:
                    saved = Path(tmp) / "v6"
                    os.rename(pointer, saved)
                    if restore_legacy:
                        try:
                            os.rename(legacy_backup, legacy)
                        except OSError:
                            os.rename(saved, pointer)
                            raise
            return {"rolled_back": previous, "active_revision": prior,
                    "legacy_in_skills": exists(legacy)}

        revision = args.revision
        check_clean_revision(revision)
        source = tree_files(revision)
        manifest = staged_manifest(revision, source)
        directory = releases / revision

        if args.action == "stage":
            if not exists(directory):
                with tempfile.TemporaryDirectory(prefix=".stage.", dir=releases) as tmp:
                    stage = Path(tmp) / revision
                    stage.mkdir()
                    for name, (blob, mode) in source.items():
                        target = stage / "skill" / name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(blob)
                        target.chmod(0o700 if mode == "100755" else 0o600)
                    write_json(stage / "manifest.json", manifest)
                    verify_stage(stage, manifest)
                    os.rename(stage, directory)
            verify_stage(directory, manifest)
            return {"staged_revision": revision, "active_revision": previous,
                    "files": len(manifest["files"])}

        verify_stage(directory, manifest)
        if (previous or exists(legacy_backup)) and exists(legacy):
            fail("Unexpected active legacy skill; resolve the conflict before activation")
        if previous == revision:
            receipt = verify_release(revision, args.tag)
            if receipt != stored_release(directory):
                fail("The active receipt does not match the requested official release")
            return {"active": True, "changed": False, **receipt}
        if previous:
            verify_stage(releases / previous)
            stored_release(releases / previous)
        if previous is None and exists(legacy_backup):
            fail("Prior migration is incomplete; leave the archived legacy skill untouched")
        if exists(legacy):
            ensure_dir(legacy)
        receipt = verify_release(revision, args.tag)
        write_json(directory / "published.json", receipt)
        archive_legacy = exists(legacy)
        write_json(transition, {"active": revision, "prior": previous,
                                "archived_legacy": archive_legacy})
        if archive_legacy:
            os.rename(legacy, legacy_backup)
        try:
            publish_skill(pointer, directory, previous)
        except (OSError, ValueError):
            if archive_legacy:
                os.rename(legacy_backup, legacy)
            raise
        if current_skill(pointer, releases) != revision:
            fail("Activation readback did not match the requested revision")
        return {"active": True, "changed": True, "legacy_archived": archive_legacy, **receipt}


def main():
    parser = argparse.ArgumentParser(
        description="Install a published HSTACK v6 pack in one CEO bot only. "
                    "Stop new turns before activation/rollback and verify a live canary afterward."
    )
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("stage", "activate", "status", "rollback"):
        command = sub.add_parser(action)
        command.add_argument("--ceo-home", required=True)
        if action in {"stage", "activate"}:
            command.add_argument("--revision", required=True)
        if action == "activate":
            command.add_argument("--tag", required=True)
    args = parser.parse_args(sys.argv[2:])
    if getattr(args, "revision", None) is not None and not REVISION.fullmatch(args.revision):
        parser.error("revision must be a lowercase full 40-digit Git SHA")
    os.umask(0o077)
    try:
        print(json.dumps(execute(args), sort_keys=True))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError) as exc:
        if isinstance(exc, subprocess.CalledProcessError):
            # Avoid printing environment-sensitive command output.
            exc = ValueError(f"{exc.cmd[0]} refused the requested verification (exit {exc.returncode})")
        print(f"HSTACK v6 CEO install: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
PY

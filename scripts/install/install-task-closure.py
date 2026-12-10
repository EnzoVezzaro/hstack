#!/usr/bin/env python3
"""Install just the HSTACK v6 closure contract into existing, named bot profiles."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import stat
import tempfile

START = b"<!-- hstack-v6-task-closure:start -->"
END = b"<!-- hstack-v6-task-closure:end -->"
SOURCE = Path(__file__).resolve().parents[2] / "skills/hstack-v6/references/task-closure.md"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


def checked_path(root, slug):
    if not SLUG.fullmatch(slug):
        raise ValueError(f"Invalid bot folder: {slug!r}")
    home = root / slug
    path = home / "SOUL.md"
    if home.is_symlink() or not home.is_dir() or path.is_symlink() or not path.is_file():
        raise ValueError(f"Not an existing real bot profile: {slug}")
    return path


def projection(old, policy):
    block = START + b"\n" + policy.strip() + b"\n" + END
    counts = (old.count(START), old.count(END))
    if counts == (0, 0):
        sep = b"\n" if old.endswith(b"\n") else b"\n\n"
        return old + sep + block + b"\n"
    if counts != (1, 1) or old.index(START) > old.index(END):
        raise ValueError("Malformed managed block; left the profile unchanged")
    a, b = old.index(START), old.index(END) + len(END)
    return old[:a] + block + old[b:]


def replace_profile(path, old, new):
    mode = stat.S_IMODE(path.stat(follow_symlinks=False).st_mode)
    fd, filename = tempfile.mkstemp(dir=path.parent, prefix=".task-closure.")
    try:
        with os.fdopen(fd, "wb") as handle:
            os.fchmod(handle.fileno(), mode)
            handle.write(new)
            handle.flush()
            os.fsync(handle.fileno())
        if path.is_symlink() or path.read_bytes() != old:
            raise RuntimeError(f"Profile changed during install: {path.parent.name}")
        os.replace(filename, path)
    finally:
        Path(filename).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bots-root", required=True, type=Path)
    parser.add_argument("--bot", action="append", required=True, help="Existing exact bot folder")
    parser.add_argument("--check", action="store_true", help="Read back; never write")
    args = parser.parse_args()
    root = args.bots_root
    try:
        if root.is_symlink() or not root.is_dir():
            raise ValueError("Bots root must be an existing real directory")
        policy = SOURCE.read_bytes()
        rows = []
        for slug in dict.fromkeys(args.bot):
            path = checked_path(root, slug)
            old = path.read_bytes()
            rows.append((slug, path, old, projection(old, policy)))
        changed = False
        for slug, path, old, new in rows:
            mismatch = old != new
            changed |= mismatch
            if mismatch and not args.check:
                replace_profile(path, old, new)
            if not args.check and path.read_bytes() != new:
                raise RuntimeError(f"Readback failed: {slug}")
            result = "missing or outdated" if mismatch and args.check else "installed" if mismatch else "verified"
            print(f"{slug}: {result}")
        print("policy SHA-256:", hashlib.sha256(policy).hexdigest())
        return int(args.check and changed)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())

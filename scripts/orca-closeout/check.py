#!/usr/bin/env python3
"""Read-only preflight for closing one Orca Git workspace. Never deletes."""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def workspace_blockers(result, path):
    if result.get("truncated") is not False:
        return ["incomplete Orca inventory"]
    rows = [r for r in result.get("worktrees", [])
            if r.get("path") and Path(r["path"]).resolve() == path]
    if len(rows) != 1:
        return ["workspace identity is missing or ambiguous"]
    row = rows[0]
    blocked = []
    if row.get("workspaceKind") != "git":
        blocked.append("not an Orca Git worktree")
    if (row.get("isMainWorktree") is not False or row.get("defaultBranch") is not False
            or row.get("isPinned") or row.get("botHome") or row.get("childWorktreeIds")):
        blocked.append("primary, pinned, or parent workspace")
    if row.get("workspaceStatus") not in {"done", "complete", "completed"}:
        blocked.append("Orca task not marked complete; retain with a next action")
    if (row.get("status") != "inactive" or row.get("terminalVerdict") != "none"
            or row.get("isActive") or row.get("hasAttachedPty")
            or row.get("liveTerminalCount") != 0 or row.get("unverifiableTerminalCount") != 0):
        blocked.append("active or unverified terminal")
    if row.get("linkedPR") or row.get("linkedIssue") or row.get("linkedItems"):
        blocked.append("linked work needs explicit review")
    if not isinstance(row.get("agents"), list):
        blocked.append("unknown agent state")
    elif row["agents"]:
        blocked.append("agent history needs handoff review")
    return blocked


def run(*args):
    return subprocess.check_output(args, text=True, stderr=subprocess.PIPE, timeout=30)


def check(path, remote, branch):
    failures = []
    git = lambda *args: run("git", "-C", str(path), *args)
    if Path(git("rev-parse", "--show-toplevel").strip()).resolve() != path:
        return ["not the root of a Git worktree"]
    if git("rev-parse", "--absolute-git-dir").strip() == git("rev-parse", "--path-format=absolute", "--git-common-dir").strip():
        return ["primary Git worktree"]
    listings = git("worktree", "list", "--porcelain", "-z")
    records = [r.split("\0") for r in listings.split("\0\0") if r]
    matches = [r for r in records if r[0] == f"worktree {path}"]
    if len(matches) != 1 or any(r == "locked" or r.startswith("locked ") for r in matches[0]):
        return ["unlisted or locked Git worktree"]
    inv = json.loads(run("orca", "worktree", "ps", "--json"))
    if inv.get("ok") is not True:
        return ["Orca could not verify the workspace"]
    failures += workspace_blockers(inv["result"], path)
    head = git("rev-parse", "HEAD").strip()
    local = git("rev-parse", "--verify", f"refs/remotes/{remote}/{branch}").strip()
    ads = git("ls-remote", "--refs", "--exit-code", remote, f"refs/heads/{branch}").splitlines()
    if len(ads) != 1 or ads[0].split("\t")[0] != local:
        failures.append("cached base does not match live remote; fetch and recheck")
    elif subprocess.run(["git", "-C", str(path), "merge-base", "--is-ancestor", head, local],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15).returncode:
        failures.append("workspace HEAD is not an ancestor of the remote base")
    if git("status", "--porcelain=v1", "--untracked-files=all", "--ignore-submodules=none"):
        failures.append("tracked or untracked work remains")
    if git("ls-files", "--others", "--ignored", "--exclude-standard", "--directory"):
        failures.append("ignored files require review and preservation")
    return failures


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("worktree", type=Path)
    p.add_argument("--remote", default="origin")
    p.add_argument("--branch", default="main")
    a = p.parse_args()
    if any(not v or v.startswith("-") for v in (a.remote, a.branch)):
        p.error("invalid remote or branch")
    try:
        reasons = check(a.worktree.resolve(strict=True), a.remote, a.branch)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        reasons = ["Git or Orca verification unavailable"]
    print(json.dumps(dict(state="retain" if reasons else "ready_for_manual_closeout",
                          reasons=reasons)))
    return 1 if reasons else 0


if __name__ == "__main__":
    sys.exit(main())

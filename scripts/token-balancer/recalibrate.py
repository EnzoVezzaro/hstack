#!/usr/bin/env python3
"""On-demand five-hour plan for Claude and Codex, built on snapshot.py.

Prints how much is left, the pace, when each side runs out and resets, and which
side should take new work, reviews and moved work. It decides nothing about
individual tasks and never starts, stops or moves an agent. Its only write is a
private file of earlier readings, needed to measure pace between two runs.
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import tempfile
import time

import snapshot

PAIR = snapshot.PAIR
MINUTE = 60_000
HOUR = 60 * MINUTE
WINDOW = 5 * HOUR
KEEP = 2 * HOUR


def default_state():
    base = os.environ.get("XDG_STATE_HOME") or pathlib.Path.home() / ".local" / "state"
    return pathlib.Path(base) / "hstack" / "five-hour-readings.json"


def account_key(entry):
    """Fingerprint of the reading's account, so a switch discards its history."""
    meta = entry.get("usageMetadata")
    account = meta.get("readingAccount") if isinstance(meta, dict) else None
    identity = account.get("accountId") if isinstance(account, dict) else None
    return hashlib.sha256(str(identity).encode()).hexdigest()[:16] if identity else None


def read_history(path):
    """Unreadable history only costs us the pace, never the current reading."""
    try:
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [r for r in data if isinstance(r, dict) and r.get("provider") in PAIR
            and snapshot.numeric(r.get("stamp")) and snapshot.numeric(r.get("used"))] if isinstance(data, list) else []


def write_history(path, readings):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent)  # created with mode 0600
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(readings, fh)
        os.replace(temporary, path)
    except BaseException:
        os.unlink(temporary)
        raise


def baselines(limits, history):
    """Most recent reading 15 to 60 minutes older than the current one, per side."""
    out = {}
    for name in PAIR:
        entry = limits.get(name)
        if not isinstance(entry, dict) or not snapshot.numeric(entry.get("updatedAt")):
            continue
        account = account_key(entry)
        eligible = [r for r in history if r["provider"] == name and r.get("account") == account
                    and 15 * MINUTE <= entry["updatedAt"] - r["stamp"] <= 60 * MINUTE]
        if eligible:
            out[name] = max(eligible, key=lambda r: r["stamp"])
    return out


def updated_history(limits, samples, history, now):
    kept = [r for r in history if 0 <= now - r["stamp"] <= KEEP]
    for name, sample in samples.items():
        if not any(r["provider"] == name and r["stamp"] == sample["stamp"] for r in kept):
            kept.append(dict(provider=name, account=account_key(limits[name]),
                             stamp=sample["stamp"], used=sample["used"], reset=sample["reset"]))
    return kept


def outlook(sample):
    """Add balance, pace and run-out time to one snapshot.balance sample."""
    if not sample:
        return dict(state="unknown", left=None, pace=None, basis=None, runs_out=None, resets=None,
                    runs_out_before_reset=False)
    used, reset, stamp = sample["used"], sample["reset"], sample["stamp"]
    pace, basis = sample.get("points_per_hour"), "recent"
    if pace is None:
        basis = None
        elapsed = stamp - (reset - WINDOW) if reset is not None else 0
        if elapsed >= HOUR:  # an earlier average says little about the rest of the window
            pace, basis = round(used * HOUR / elapsed, 2), "window average"
    runs_out = stamp if used >= 100 else stamp + (100 - used) * HOUR / pace if pace else None
    return dict(state=sample["state"], left=round(100 - used, 2), pace=pace, basis=basis,
                runs_out=runs_out, resets=reset,
                runs_out_before_reset=bool(runs_out is not None and reset is not None and runs_out < reset))


def plan(decision, prefer=None, now=0):
    sides = {name: outlook(decision["samples"].get(name)) for name in PAIR}
    other = dict(zip(PAIR, PAIR[::-1]))
    # Ordinary work stops at the reserve. Reviews may use the reserve itself.
    open_for_work = [n for n in PAIR if sides[n]["state"] not in ("unknown", "hold")]
    open_for_review = [n for n in PAIR if sides[n]["left"]]

    review_rule = None
    if prefer:
        order = (prefer, other[prefer])
        work = next((n for n in order if n in open_for_work), "wait")
        review = next((n for n in order if n in open_for_review), "wait")
        fallback = other[prefer] if work == prefer and other[prefer] in open_for_work else None
    else:
        work = decision["next"]
        fallback = other[work] if work in PAIR and other[work] in open_for_work else None
        review = ("opposite side from the author" if len(open_for_review) == 2
                  else open_for_review[0] if open_for_review else "wait")
        if review in PAIR:
            # No owner priority: a second instance of the author's own model is not enough.
            review_rule = (f"{review}-authored work needs a different included model there, "
                           f"or waits for {other[review]}")

    def expiring(name):
        reset = sides[name]["resets"]
        return reset is not None and reset - now <= 10 * MINUTE

    pressed = [n for n in PAIR if sides[n]["state"] == "hold"
               or sides[n]["state"] == "slow" and not expiring(n)]
    healthy = [n for n in PAIR if sides[n]["state"] in ("provisional", "recent")]
    # Never move work off the side that is being sent new work. In a tie between two
    # pressed sides, one keeps working and the other is relieved.
    keep = work if work in PAIR else PAIR[0] if not healthy and open_for_work else None
    pressed = [n for n in pressed if n != keep]
    pause = [dict(side=n, move_to=other[n] if other[n] in healthy else None) for n in pressed]

    warnings = []
    for name in PAIR:
        side = sides[name]
        if side["state"] == "unknown":
            warnings.append(f"{name}: no fresh five-hour reading, so it gets no new work.")
        elif side["left"] == 0:
            warnings.append(f"{name}: five-hour window used up. Wait for the reset; do not use paid credits.")
        elif side["state"] == "hold":
            warnings.append(f"{name}: only the {decision['reserve']}% review reserve is left.")
        elif side["runs_out_before_reset"]:
            text = f"{name}: at this pace it runs out at {clock(side['runs_out'])}, before its reset at {clock(side['resets'])}."
            if side["basis"] != "recent":
                text += " This is a window average; run again in 15 minutes before pausing work for it."
            warnings.append(text)
        elif side["state"] == "slow":
            warnings.append(f"{name}: at this pace it reaches the {decision['reserve']}% review reserve before its reset.")
    if prefer and work != prefer:
        warnings.append(f"Priority {prefer} cannot take ordinary work now; "
                        + (f"using {work}." if work != "wait" else "neither side can."))
    return dict(sides=sides, priority=prefer, new_work=work, reviews=review, review_rule=review_rule, fallback=fallback,
                pause=pause, warnings=warnings, reserve=decision["reserve"])


def clock(stamp):
    return dt.datetime.fromtimestamp(stamp / 1000).strftime("%a %H:%M") if stamp is not None else "?"


def report(result):
    lines = []
    for name, side in result["sides"].items():
        if side["state"] == "unknown":
            lines.append(f"{name}: unknown")
            continue
        pace = f"{side['pace']:g} points/h ({side['basis']})" if side["pace"] is not None else "pace not measured yet"
        if side["left"] == 0:
            end = "used up"
        elif side["runs_out"] is None:
            end = "no run-out expected" if side["pace"] == 0 else "run-out unknown"
        elif side["resets"] is None:
            end = f"runs out {clock(side['runs_out'])}"
        elif side["runs_out_before_reset"]:
            end = f"runs out {clock(side['runs_out'])}, BEFORE reset"
        else:
            end = "lasts until reset"
        lines.append(f"{name}: {side['left']:g}% left, {pace}, {end}, resets {clock(side['resets'])}")
    priority = f" (priority {result['priority']})" if result["priority"] else ""
    lines.append(f"New work: {result['new_work']}{priority}, fallback: {result['fallback'] or 'none'}")
    lines.append(f"Reviews: {result['reviews']}, separate instance, never the author"
                 + (f"; {result['review_rule']}" if result["review_rule"] else ""))
    for item in result["pause"]:
        target = f"move it to {item['move_to']}" if item["move_to"] else "keep it paused until a reset"
        lines.append(f"Pause: least urgent {item['side']} work at a clean commit, then {target}")
    if not result["pause"]:
        lines.append("Pause: nothing")
    lines += [f"Warning: {text}" for text in result["warnings"]]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("prefer", nargs="?", choices=PAIR, help="side that gets new work and reviews first")
    parser.add_argument("--input", help="saved `orca account list --json` payload")
    parser.add_argument("--json", action="store_true", help="print JSON instead of the brief report")
    parser.add_argument("--reserve", type=int, default=snapshot.TIGHT, help="percent reserved for review and fixes")
    parser.add_argument("--state", type=pathlib.Path, default=default_state(), help="private file of earlier readings")
    args = parser.parse_args(argv)
    if not 1 <= args.reserve <= 99:
        parser.error("reserve must be 1 to 99")
    limits, now = snapshot.load(args.input), time.time() * 1000
    history = read_history(args.state)
    decision = snapshot.balance(limits, baselines(limits, history), args.reserve, now)
    result = plan(decision, args.prefer, now)
    if not args.input:
        try:
            write_history(args.state, updated_history(limits, decision["samples"], history, now))
        except OSError:
            result["warnings"].append("Could not save this reading, so the next run cannot measure pace from it.")
    print(json.dumps(result, indent=2) if args.json else report(result))


if __name__ == "__main__":
    main()

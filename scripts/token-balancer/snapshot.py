#!/usr/bin/env python3
"""Read-only provider headroom and OpenCode availability snapshot.

Reads Orca's structured account and installed-agent reports, OpenCode's model
catalog, and a narrowly filtered Orca session search. No agents are launched.
Only allowlisted fields and sanitized error classes leave this script.
"""

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time

PAIR = ("claude", "codex")

READY = 40
TIGHT = 15
TARGET_MODELS = ("opencode/hy4-flash-free",)
USAGE_LIMIT_TEXT = "Free usage limit reached"


def run_json(command, timeout=20):
    """Return parsed JSON, or a safe error class without raw stderr/stdout."""
    try:
        process = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, "timeout"
    except OSError:
        return None, "command_unavailable"
    if process.returncode:
        return None, "command_failed"
    try:
        return json.loads(process.stdout), None
    except (json.JSONDecodeError, TypeError):
        return None, "invalid_json"


def load(path=None):
    if path:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    else:
        data, error = run_json(["orca", "account", "list", "--json"], timeout=60)
        if error:
            sys.exit(f"orca account list unavailable ({error}); subscription headroom is unknown.")
    if not data.get("ok", True):
        sys.exit("orca account list returned ok=false; subscription headroom is unknown.")
    limits = data.get("result", data).get("rateLimits")
    if not isinstance(limits, dict):
        sys.exit("This Orca version reports no rateLimits; subscription headroom is unknown.")
    return limits


def windows(entry):
    """Every usage window the provider reported, as (name, used%, reset)."""
    out = []
    for key in ("session", "weekly", "fableWeekly", "monthly"):
        window = entry.get(key)
        if isinstance(window, dict) and numeric(window.get("usedPercent")):
            out.append((key, min(100, window["usedPercent"]), reset_of(window)))
    for index, bucket in enumerate(entry.get("buckets") or [], start=1):
        if isinstance(bucket, dict) and numeric(bucket.get("usedPercent")):
            out.append((f"bucket-{index}", min(100, bucket["usedPercent"]), reset_of(bucket)))
    return out


def numeric(value):
    return type(value) in (int, float) and 0 <= value < 10**14


def reset_of(window):
    if numeric(window.get("resetsAt")) and window["resetsAt"]:
        return dt.datetime.fromtimestamp(window["resetsAt"] / 1000).isoformat(timespec="minutes")
    description = window.get("resetDescription")
    if isinstance(description, str) and re.fullmatch(r"\d{1,2}:\d{2}(?:\s?[AP]M)?", description):
        return description
    return None


def band(headroom, reserve=None):
    if headroom is None:
        return "unknown"
    if (reserve is None and headroom < TIGHT) or (reserve is not None and headroom <= reserve):
        return "hold"
    return "ready" if headroom >= READY else "tight"


def error_class(error):
    """Classify provider text without returning any potentially identifying text."""
    lowered = str(error or "").lower()
    if "no opencode go subscription" in lowered or "no opencodego subscription" in lowered:
        return "no_go_subscription"
    if "free usage limit reached" in lowered or "usage limit" in lowered:
        return "usage_limit"
    if "not signed in" in lowered or "not configured" in lowered:
        return "provider_not_configured"
    return "provider_error" if error else None


def summarize(limits, reserve=TIGHT):
    rows = []
    for name, entry in limits.items():
        if not isinstance(entry, dict) or "status" not in entry:
            continue
        provider = entry.get("provider", name)
        if provider == "opencodeGo" or name == "opencodeGo":
            provider = "opencode-go"
        wins = windows(entry) if entry.get("status") == "ok" else []
        eligible = [w for w in wins if w[0] == "session"] if provider in PAIR else wins
        binding = max(eligible, key=lambda window: window[1], default=None)
        headroom = 100 - binding[1] if binding else None
        err = error_class(entry.get("error"))
        note = {
            "no_go_subscription": "No OpenCode Go subscription reported by Orca.",
            "usage_limit": "Provider reported a usage limit.",
            "provider_not_configured": "Provider is not signed in or configured.",
            "provider_error": "Provider status contains an error.",
        }.get(err)
        rows.append({
            "provider": provider,
            "status": entry.get("status"),
            "plan": entry.get("planType"),
            "windows": {window: used for window, used, _ in wins},
            "headroom": headroom,
            "binding_window": binding[0] if binding else None,
            "resets": binding[2] if binding else None,
            "band": band(headroom, reserve if provider in PAIR else None),
            "error_class": err,
            "note": note,
            "observed": reset_of({"resetsAt": entry["updatedAt"]}) if entry.get("updatedAt") else None,
        })
    order = {"ready": 0, "tight": 1, "hold": 2, "unknown": 3}
    return sorted(rows, key=lambda row: (order[row["band"]], -(row["headroom"] or 0)))


def _agent_names(data):
    agents = data.get("result", data).get("agents", [])
    return {item.get("id") for item in agents if isinstance(item, dict) and isinstance(item.get("id"), str)}


def agent_availability(agent_names, error=None):
    output = {}
    for agent in ("opencode", "opencode2"):
        state = "unknown" if error else ("available" if agent in agent_names else "unavailable")
        output[agent] = {"state": state, "source": "orca agent installed --json"}
        if error:
            output[agent]["error"] = error
    return output


def model_availability(catalog_text=None, error=None):
    """Catalog presence is model availability evidence, not proof of quota/run success."""
    catalog = set()
    if catalog_text is not None:
        for line in catalog_text.splitlines():
            match = re.search(r"(?<![\w.-])([\w.-]+/[\w./+-]+)(?![\w./+-])", line)
            if match:
                catalog.add(match.group(1))
    if catalog_text is not None and not catalog_text.strip() and not error:
        error = "invalid_response"
    output = {}
    for model in TARGET_MODELS:
        state = "unknown" if error or catalog_text is None else (
            "available" if model in catalog else "unavailable"
        )
        output[model] = {"state": state, "source": "opencode models"}
        if error:
            output[model]["error"] = error
    return output


def recent_usage_failure(hits=None, error=None):
    """Expose the existence of matching runs only; never return session metadata."""
    if error or hits is None:
        return {
            "state": "unknown",
            "source": 'orca search "Free usage limit reached" --agent opencode2 --sort newest --json',
            "error": error or "no_search_result",
        }
    matching = [hit for hit in hits if isinstance(hit, dict)]
    return {
        "state": "observed" if matching else "not_observed",
        "source": 'orca search "Free usage limit reached" --agent opencode2 --sort newest --json',
        "matching_runs": len(matching),
        "evidence": "Search matched the usage-limit phrase in OpenCode2 run history." if matching else None,
    }


def live_availability():
    installed, agent_error = run_json(["orca", "agent", "installed", "--json"])
    valid_agent_response = isinstance(installed, dict) and isinstance(installed.get("result", installed), dict)
    agent_names = _agent_names(installed) if valid_agent_response and installed.get("ok", True) else set()
    if installed and not installed.get("ok", True):
        agent_error = "command_failed"
    elif installed and not valid_agent_response:
        agent_error = "invalid_json"

    try:
        process = subprocess.run(["opencode", "models"], capture_output=True, text=True, timeout=20)
        catalog, model_error = (process.stdout, None) if process.returncode == 0 else (None, "command_failed")
    except subprocess.TimeoutExpired:
        catalog, model_error = None, "timeout"
    except OSError:
        catalog, model_error = None, "command_unavailable"

    result, search_error = run_json([
        "orca", "search", USAGE_LIMIT_TEXT, "--agent", "opencode2", "--sort", "newest", "--limit", "10", "--json"
    ])
    hits = result.get("result", {}).get("hits") if result and result.get("ok", True) else None
    if result and not result.get("ok", True):
        search_error = "command_failed"

    return {
        "agents": agent_availability(agent_names, agent_error),
        "models": model_availability(catalog, model_error),
        "recent_run_failure": recent_usage_failure(hits, search_error),
    }


def balance(limits, previous, reserve, now):
    """Orca timestamps are milliseconds. Only compare recent samples in one session."""
    samples = {}
    candidates = {}
    for name in PAIR:
        entry = limits.get(name)
        if not isinstance(entry, dict) or entry.get("status") != "ok":
            continue
        session = entry.get("session")
        if not isinstance(session, dict):
            continue
        used, reset, stamp = session.get("usedPercent"), session.get("resetsAt"), entry.get("updatedAt")
        if not numeric(used) or used > 100 or not numeric(stamp) or not 0 <= now - stamp <= 600_000:
            continue
        if reset is not None and not (numeric(reset) and now < reset <= stamp + 18_060_000):
            continue
        sample = samples[name] = dict(used=used, reset=reset, stamp=stamp, state="provisional")
        old = previous.get(name, {})
        if (reset is not None and isinstance(old, dict) and old.get("reset") == reset and numeric(old.get("stamp")) and numeric(old.get("used"))
                and 900_000 <= stamp - old["stamp"] <= 3_600_000 and old["used"] <= used):
            rate = (used - old["used"]) * 3_600_000 / (stamp - old["stamp"])
            end = used + rate * (reset - stamp) / 3_600_000
            sample.update(points_per_hour=round(rate, 2), projected=round(end, 2), state="recent")
        if used >= 100 - reserve:
            sample["state"] = "hold"
        else:
            if sample.get("projected", 0) >= 100 - reserve:
                sample["state"] = "slow"
            candidates[name] = sample
    # Compare like with like. With only one speed, compare current use provisionally.
    metric = "projected" if all("projected" in x for x in candidates.values()) else "used"

    def priority(name):
        item = candidates[name]
        expiring = item["reset"] is not None and item["reset"] - now <= 600_000
        return (item["state"] == "slow", not expiring, item[metric])

    ranked = sorted(candidates, key=priority)
    choice = ranked[0] if ranked else "wait"
    if len(ranked) == 2 and priority(ranked[0]) == priority(ranked[1]):
        choice = "keep split"
    if len(ranked) == 2 and priority(ranked[0])[0] != priority(ranked[1])[0]:
        metric = "pressure"
    elif choice in candidates and not priority(choice)[1]:
        metric = "expiring"
    return dict(samples=samples, next=choice, metric=metric, reserve=reserve)


def snapshot(limits, availability=None, previous=None, reserve=TIGHT):
    decision = balance(limits, previous or {}, reserve, time.time() * 1000)
    rows = summarize(limits, reserve)
    for row in rows:
        if row["provider"] in PAIR:
            sample = decision["samples"].get(row["provider"])
            if not sample:
                row["band"] = "unknown"
            elif sample["state"] in ("hold", "slow"):
                row["band"] = sample["state"]
    return {"subscriptions": rows, "balance": decision, "opencode": availability or live_availability()}


def table(data):
    rows = data["subscriptions"]
    lines = [f"{'provider':<13}{'band':<9}{'left':>5}  {'binding window':<22}{'resets':<18}note"]
    for row in rows:
        left = f"{row['headroom']}%" if row["headroom"] is not None else "?"
        lines.append(f"{row['provider']:<13}{row['band']:<9}{left:>5}  {(row['binding_window'] or '-'):<22}"
                     f"{(row['resets'] or '-'):<18}{row['note'] or ''}")
    decision = data["balance"]
    for name in PAIR:
        sample = decision["samples"].get(name, {})
        row = next((r for r in rows if r["provider"] == name), {})
        weekly = row.get("windows", {}).get("weekly", "?")
        lines.append(f"{name} 5h: {sample.get('state', 'unknown')}, used {sample.get('used', '?')}%, "
                     f"{sample.get('points_per_hour', '?')} points/h, projected {sample.get('projected', '?')}%, "
                     f"weekly warning only: {weekly}%")
    lines.append(f"Next: {decision['next']} by {decision['metric']} (reserve {decision['reserve']}%)")
    lines.append("\nOpenCode agents:")
    for agent, item in data["opencode"]["agents"].items():
        lines.append(f"  {agent}: {item['state']} ({item['source']}{', ' + item['error'] if item.get('error') else ''})")
    lines.append("OpenCode models:")
    for model, item in data["opencode"]["models"].items():
        lines.append(f"  {model}: {item['state']} ({item['source']}{', ' + item['error'] if item.get('error') else ''})")
    failure = data["opencode"]["recent_run_failure"]
    lines.append(f"Recent OpenCode2 run failure: {failure['state']} ({failure.get('evidence') or failure.get('error') or failure['source']})")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", help="saved `orca account list --json` payload")
    parser.add_argument("--json", action="store_true", help="print JSON instead of a table")
    parser.add_argument("--previous", type=argparse.FileType("r"), help="earlier snapshot --json")
    parser.add_argument("--reserve", type=int, default=TIGHT, help="percent reserved for review and fixes")
    args = parser.parse_args()
    if not 1 <= args.reserve <= 99:
        parser.error("reserve must be 1 to 99")
    previous = json.load(args.previous)["balance"]["samples"] if args.previous else {}
    data = snapshot(load(args.input), previous=previous, reserve=args.reserve)
    print(json.dumps(data, indent=2) if args.json else table(data))


if __name__ == "__main__":
    main()

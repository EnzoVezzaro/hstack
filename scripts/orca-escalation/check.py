#!/usr/bin/env python3
"""Read-only V6 preflight for an Orca escalation; never changes a task."""

import argparse
from datetime import datetime
from decimal import Decimal, InvalidOperation
import json
import re
import sys


OWNER_ROUTES = {"spend": "needs-you", "required-human-step": "human-handoff"}
NON_OWNER_ROUTES = {
    "operational-decision": "in-progress",
    "verification": "in-progress",
    "dependency": "waiting",
    "access": "waiting",
    "outside-authority": "internal-escalation",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def field(obj, key):
    value = obj.get(key)
    require(isinstance(value, str) and bool(value.strip()), f"{key} is required")
    return value.strip()


def version(obj, key):
    value = obj.get(key)
    require(type(value) is int and value > 0, f"{key} must be a positive integer")
    return value


def valid_time(obj, key):
    s = field(obj, key)
    try:
        stamp = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        stamp = None
    require(stamp is not None and stamp.utcoffset() is not None,
            f"{key} needs an ISO timestamp with a timezone")
    return s


def recommend(payload):
    require(isinstance(payload, dict), "input must be an object")
    proposal, snapshot = payload.get("proposal"), payload.get("snapshot")
    require(isinstance(proposal, dict) and isinstance(snapshot, dict),
            "proposal and snapshot must be objects")
    item_id = field(proposal, "item_id")
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", item_id) is not None,
            "invalid Orca item identifier")
    expected = version(proposal, "expected_version")
    require(field(snapshot, "item_id") == item_id, "item identity mismatch")
    require(version(snapshot, "version") == expected, "stale item version; re-read Orca")
    require(snapshot.get("closed") is False, "item is closed or state is unknown")
    reason = field(proposal, "reason")
    route = OWNER_ROUTES.get(reason) or NON_OWNER_ROUTES.get(reason)
    require(route is not None, "unrecognized blocker; no owner notification")
    result = {
        "item_id": item_id,
        "expected_version": expected,
        "route": route,
        "owner": field(proposal, "owner"),
        "next_action": field(proposal, "next_action"),
        "evidence_ref": field(proposal, "evidence_ref"),
        "continue_unblocked_siblings": True,
        "notify_owner": False,
    }
    if route == "waiting":
        result["next_check_at"] = valid_time(proposal, "next_check_at")
    if route in {"waiting", "in-progress"}:
        argv = ["orca", "bot", "item", "set", item_id, "--expected-version", str(expected),
                "--status", route]
        if route == "waiting":
            # Orca expects a short note about what will wake the owner. A date
            # alone does not create a reminder; the caller owns that action.
            note = f'{result["next_action"]} (recheck {result["next_check_at"]})'
            require("\n" not in note and "\r" not in note and len(note) <= 200,
                    "Waiting note must be one line up to 200 characters")
            argv += ["--note", note]
        result["orca_argv"] = [*argv, "--json"]
    if reason not in OWNER_ROUTES:
        return result

    boundary = field(proposal, "boundary_key")
    if reason == "spend":
        amount = field(proposal, "max_amount")
        currency = field(proposal, "currency")
        field(proposal, "cost_basis")
        try:
            cap = Decimal(amount)
        except InvalidOperation:
            cap = Decimal(0)
        require(cap.is_finite() and cap > 0, "spend needs a finite positive maximum amount")
        require(len(currency) == 3 and currency.isascii() and currency.isalpha()
                and currency.isupper(), "spend needs a three-letter currency code")
        field(proposal, "beneficiary")
        field(proposal, "no_cost_alternative")
        field(proposal, "question")
    else:
        field(proposal, "service")
        field(proposal, "manual_step")
        field(proposal, "authorized_alternatives_checked")
        require(proposal.get("platform_requires_person") is True,
                "missing evidence of a platform-required personal step")

    rows = snapshot.get("open_escalations")
    require(snapshot.get("inventory_complete") is True and isinstance(rows, list),
            "owner boundary inventory incomplete; do not notify")
    matches = []
    for row in rows:
        require(isinstance(row, dict), "invalid owner boundary record")
        existing_id = field(row, "item_id")
        if field(row, "boundary_key") == boundary:
            matches.append(existing_id)
    if matches:
        return {**result, "route": "link-existing", "existing_items": sorted(set(matches))}
    return {**result, "boundary_key": boundary, "notify_owner": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        result = recommend(json.load(sys.stdin))
    except ValueError as exc:
        print(json.dumps({"route": "blocked", "notify_owner": False, "reason": str(exc)}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())

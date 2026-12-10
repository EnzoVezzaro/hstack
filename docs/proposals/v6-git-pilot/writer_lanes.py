"""Pure checks for declared pilot plans and verification receipts."""

from dataclasses import dataclass
from itertools import product
import re


@dataclass(frozen=True)
class Lane:
    owner: str
    workspace: str
    session: str
    globs: tuple[str, ...]
    contracts: tuple[str, ...]


@dataclass(frozen=True)
class Plan:
    repo: str
    pr: int
    workspace: str
    owner: str
    base: str
    head: str
    lease: str
    lanes: tuple[Lane, ...]


@dataclass(frozen=True)
class Receipt:
    plan: Plan
    integrated_sha: str
    verifier: str
    read_only: bool
    passed: bool


def named(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/@-]*", value)
        and value.casefold() not in {"unknown", "pending", "unassigned", "none", "tbd"}
    )


def exact_sha(value):
    return isinstance(value, str) and re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", value)


def scope_root(glob):
    # Accept exact paths and recursive directory claims. Reject ambiguous globs.
    parts = glob.removesuffix("/**").split("/") if isinstance(glob, str) else [""]
    if any(part in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9_.-]+", part) for part in parts):
        raise ValueError(f"unsupported file claim: {glob!r}")
    return "/".join(parts).casefold()


def validate_plan(plan, contract_owners):
    """Require one or two disjoint lanes against the PR owner's contract inventory."""
    if not all(named(value) for value in (plan.repo, plan.workspace, plan.owner, plan.lease)):
        raise ValueError("missing PR or lease identity")
    if type(plan.pr) is not int or plan.pr < 1 or not (exact_sha(plan.base) and exact_sha(plan.head)):
        raise ValueError("require PR number and full base/head SHAs")
    if not isinstance(plan.lanes, tuple) or not 1 <= len(plan.lanes) <= 2:
        raise ValueError("require one or two writer lanes")

    claimed_paths = []
    claimed_contracts = set()
    workspaces = {plan.workspace.casefold()}
    writers = set()
    sessions = set()
    for lane in plan.lanes:
        if not all(named(value) for value in (lane.workspace, lane.owner, lane.session)):
            raise ValueError("missing lane workspace, owner or session")
        if (lane.workspace.casefold() in workspaces or lane.owner.casefold() in writers
                or lane.session.casefold() in sessions):
            raise ValueError("duplicate lane workspace, writer or session")
        workspaces.add(lane.workspace.casefold())
        writers.add(lane.owner.casefold())
        sessions.add(lane.session.casefold())

        if any(not isinstance(claims, tuple) or not claims for claims in (lane.globs, lane.contracts)):
            raise ValueError("require file and semantic contract claims")
        paths = tuple(scope_root(glob) for glob in lane.globs)
        if any(not named(contract) or contract not in contract_owners for contract in lane.contracts):
            raise ValueError("unknown semantic contract")
        if claimed_contracts.intersection(lane.contracts):
            raise ValueError("overlapping semantic contract")
        for left, right in product(claimed_paths, paths):
            if left == right or left.startswith(right + "/") or right.startswith(left + "/"):
                raise ValueError("overlapping file claims")
        claimed_paths.extend(paths)
        claimed_contracts.update(lane.contracts)

    for lane in plan.lanes:
        for contract in lane.contracts:
            owner = contract_owners[contract]
            if owner is not None and (
                len(plan.lanes) != 1 or not named(owner) or lane.owner.casefold() != owner.casefold()
            ):
                raise ValueError("shared contract requires its owner in a serial lane")


def validate_receipt(plan, integrated_sha, receipt):
    """Compare evidence to the rechecked plan and integrated SHA."""
    if not exact_sha(integrated_sha) or receipt.plan != plan or receipt.integrated_sha != integrated_sha:
        raise ValueError("stale verification receipt")
    writers = {owner.casefold() for owner in (plan.owner, *(lane.owner for lane in plan.lanes))}
    if not named(receipt.verifier) or receipt.verifier.casefold() in writers:
        raise ValueError("verification requires an independent reviewer")
    if receipt.read_only is not True or receipt.passed is not True:
        raise ValueError("require passing read-only verification")

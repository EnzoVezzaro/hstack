#!/usr/bin/env python3
"""Read-only post-install proof on synthetic tasks, not an Orca dispatch."""
import copy
import json

from plan import plan
from test_plan import NOW, fixture

wave = fixture(4)
wave["snapshot"]["tasks"][0]["state"] = "waiting"
wave["snapshot"]["tasks"][1]["state"] = "in_progress"
worker = copy.deepcopy(wave["request"]["lanes"][1])
worker.update(dispatch="synthetic-existing-dispatch", liveness="live")
wave["snapshot"]["workers"] = [worker]

receipt = plan(wave, NOW)
candidates = [x["task"] for x in receipt["start_candidates"]]
holds = {x["task"]: x["reason"] for x in receipt["held"]}
if candidates != ["t2", "t3"] or list(holds) != ["t0", "t1"] or receipt["initial_capacity"] != 3:
    raise SystemExit("unexpected synthetic wave")
print(json.dumps({"synthetic": True, "candidates": candidates, "holds": holds,
                  "dispatches_executed": 0, "initial_capacity": 3}, sort_keys=True))

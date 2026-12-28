"""Validate a plan and compute its schedule risk with moncapro.

Usage: python -m src.simulate data/cases/house-move.json
"""

import copy
import json
import sys

from moncapro import Project, build_schedule
from moncapro.simulation import simulate

SUCCESSOR_FIELD = {"FS": "successors", "SS": "successors_aa", "FF": "successors_ee", "SF": "successors_ae"}
DURATION_KEYS = ("min", "likely", "max")


def apply_missing(plan, missing):
    """Return a copy of the plan without the durations listed as '<task>.duration'."""
    plan = copy.deepcopy(plan)
    tasks = {t["id"]: t for t in plan["tasks"]}
    for entry in missing:
        task_id, field = entry.rsplit(".", 1)
        if field != "duration":
            raise ValueError(f"Unsupported missing field: {entry}")
        tasks[task_id].update(dict.fromkeys(DURATION_KEYS))
    return plan


def to_project(plan):
    missing = [f"{t['id']}.duration" for t in plan["tasks"] if any(t[k] is None for k in DURATION_KEYS)]
    if missing:
        raise ValueError("Missing data: " + ", ".join(missing))

    numbers = {t["id"]: i for i, t in enumerate(plan["tasks"], start=1)}
    tasks = {}
    for t in plan["tasks"]:
        if not 0 <= t["min"] <= t["likely"] <= t["max"]:
            raise ValueError(f"Invalid duration range: {t['id']}")
        tasks[t["id"]] = {"id": numbers[t["id"]], "name": t["name"], "duration": f"{t['likely']}d", "successors": []}
        if t["min"] < t["max"]:
            tasks[t["id"]]["duration_range"] = [f"{t['min']}d", f"{t['max']}d"]
    for t in plan["tasks"]:
        for dep in t["depends_on"]:
            tasks[dep["task"]].setdefault(SUCCESSOR_FIELD[dep["type"]], []).append(numbers[t["id"]])
    return Project.model_validate({"project": "plan", "tasks": list(tasks.values())})


def simulate_plan(plan, runs=5000, seed=None):
    """Return planned duration, critical path, percentiles and deadline probability, in working days."""
    project = to_project(plan)
    ids = {i: t["id"] for i, t in enumerate(plan["tasks"], start=1)}
    schedule = build_schedule(project)
    result = {
        "planned_days": schedule.cpm.project_end_days,
        "critical_path": [ids[i] for i, t in schedule.cpm.tasks.items() if t.is_critical and i in ids],
    }
    if all(t["min"] == t["max"] for t in plan["tasks"]):  # nothing varies, so there is no risk to estimate
        return result | dict.fromkeys(
            ("p50_days", "p80_days", "planned_probability", "deadline_probability", "criticality"))
    sim = simulate(project, runs=runs, seed=seed)
    return result | {
        "p50_days": sim.percentile(50),
        "p80_days": sim.percentile(80),
        "planned_probability": sim.probability_by(schedule.cpm.project_end_days),
        "deadline_probability": None if plan["deadline_days"] is None else sim.probability_by(plan["deadline_days"]),
        "criticality": {ids[i]: rate for i, rate in sim.criticality.items() if i in ids},
    }


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        case = json.load(f)
    print(json.dumps(simulate_plan(case["plan"], seed=1), indent=2))

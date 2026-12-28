import copy
import random

import pytest

from src.simulate import apply_missing, simulate_plan



def task(name, low, likely, high, *after):
    return {"id": name, "name": name, "min": low, "likely": likely, "max": high,
            "depends_on": [{"task": other, "type": kind} for other, kind in after]}


PLAN = {"deadline_days": 42, "tasks": [
    task("base", 20, 25, 40), task("extra", 8, 10, 15, ("base", "FS")),
    task("drains", 10, 15, 24, ("base", "FF")), task("handover", 0, 0, 0, ("extra", "FS"), ("drains", "FS"))]}


def independent_ends(runs=200_000):
    """End dates computed without moncapro, from the network's own formula."""
    rng = random.Random(1)
    ends = []
    for _ in range(runs):
        base = rng.triangular(20, 40, 25)
        extra = rng.triangular(8, 15, 10)
        drains = rng.triangular(10, 24, 15)
        ends.append(max(base + extra, base, drains))
    return sorted(ends)


def test_planned_duration_and_critical_path():
    result = simulate_plan(PLAN, runs=50, seed=1)
    assert result["planned_days"] == pytest.approx(35)
    assert result["critical_path"] == ["base", "extra", "handover"]


def test_simulation_matches_independent_calculation():
    result = simulate_plan(PLAN, runs=5000, seed=1)
    ends = independent_ends()
    assert result["p50_days"] == pytest.approx(ends[len(ends) // 2], abs=0.4)
    assert result["p80_days"] == pytest.approx(ends[int(len(ends) * 0.8)], abs=0.4)
    expected = sum(e <= 42 for e in ends) / len(ends)
    assert result["deadline_probability"] == pytest.approx(expected, abs=0.03)


def test_finish_to_finish_is_respected():
    plan = copy.deepcopy(PLAN)
    drains = next(t for t in plan["tasks"] if t["id"] == "drains")
    drains.update(min=80, likely=80, max=80)
    assert simulate_plan(plan, runs=20, seed=1)["planned_days"] == pytest.approx(80)


def test_missing_duration_is_reported_not_invented():
    plan = apply_missing(PLAN, ["extra.duration"])
    with pytest.raises(ValueError, match="extra.duration"):
        simulate_plan(plan)
    assert PLAN["tasks"][1]["likely"] == 10

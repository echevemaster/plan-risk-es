import json
import random
import re
from pathlib import Path

import pytest

from src.briefs import render
from src.simulate import apply_missing, simulate_plan

ROOT = Path(__file__).parents[1]
CASES = {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / "data/cases").glob("*.json"))}
EXAMPLES = [(c, e) for c in CASES.values() for e in c["examples"]]
PLANNED_DAYS = {"software-release": 47, "conference": 52, "house-move": 15,
                "cafe-opening-ar": 35, "restaurant-opening-mx": 65}


UNITS = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince".split()


def mentions(text, days):
    """True if the text states this number of working days, in digits, words or weeks."""
    forms = [str(days)] + ([UNITS[days]] if days < len(UNITS) else [])
    forms += {1: ["un", "una"], 16: ["dieciséis"], 18: ["dieciocho"], 20: ["veinte"], 25: ["veinticinco"], 30: ["treinta"],
              35: ["treinta y cinco"], 60: ["sesenta"]}.get(days, [])
    if days % 5 == 0:
        weeks = days // 5
        forms += [f"{weeks} semanas", f"{UNITS[weeks]} semanas"] if weeks > 1 and weeks < 13 else ["una semana"] * (weeks == 1)
    return any(re.search(rf"\b{re.escape(f)}\b", text, re.I) for f in forms)


def finish(plan, durations):
    """Forward pass written without moncapro. Tasks must be listed after their dependencies."""
    start, end = {}, {}
    for t in plan["tasks"]:
        d = durations[t["id"]]
        bounds = [0]
        for dep in t["depends_on"]:
            other = dep["task"]
            bounds.append({"FS": end[other], "SS": start[other], "FF": end[other] - d}[dep["type"]])
        start[t["id"]] = max(bounds)
        end[t["id"]] = start[t["id"]] + d
    return max(end.values())


def test_every_case_has_an_expected_duration():
    assert CASES.keys() == PLANNED_DAYS.keys()
    assert all(name == case["case_id"] for name, case in CASES.items())


@pytest.mark.parametrize("name", PLANNED_DAYS)
def test_simulation_matches_independent_calculation(name):
    plan = CASES[name]["plan"]
    rng = random.Random(2)
    ends = sorted(
        finish(plan, {t["id"]: rng.triangular(t["min"], t["max"], t["likely"]) for t in plan["tasks"]})
        for _ in range(20_000)
    )
    result = simulate_plan(plan, runs=3000, seed=1)
    assert result["planned_days"] == pytest.approx(PLANNED_DAYS[name])
    assert result["p50_days"] == pytest.approx(ends[10_000], rel=0.01)
    assert result["p80_days"] == pytest.approx(ends[16_000], rel=0.01)
    on_time = sum(e <= plan["deadline_days"] for e in ends) / len(ends)
    assert result["deadline_probability"] == pytest.approx(on_time, abs=0.04)


@pytest.mark.parametrize("case,example", EXAMPLES, ids=lambda x: x.get("id", ""))
def test_example(case, example):
    plan = apply_missing(case["plan"], example["missing"])
    if example["missing"]:
        with pytest.raises(ValueError, match="Missing data"):
            simulate_plan(plan)
    text = (ROOT / "data/descriptions" / f"{example['id']}.txt").read_text().strip()
    if not text:
        pytest.skip("description not written yet")
    numbers = {t[k] for t in plan["tasks"] for k in ("min", "likely", "max")} - {0, None}
    absent = [n for n in sorted(numbers | {plan["deadline_days"]}) if not mentions(text, n)]
    assert absent == []


def test_every_description_declares_author_and_country():
    for _, example in EXAMPLES:
        assert example["author"] in {"llm", "human"}
        assert re.fullmatch("[A-Z]{2}", example["country"])


def test_briefs_are_up_to_date():
    assert (ROOT / "docs/briefs.md").read_text() == render(CASES.values())


def test_brief_hides_the_missing_duration():
    case = CASES["house-move"]
    example = next(e for e in case["examples"] if e["missing"])
    brief = render([{**case, "examples": [example]}])
    assert "no se sabe" in brief
    assert "entre 5 y 20" not in brief

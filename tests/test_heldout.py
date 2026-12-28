"""The ten held-out texts: written after the relation fix was chosen, never used to adjust it."""

import json
from pathlib import Path

import pytest

from src.evaluate import examples
from src.score import match
from src.simulate import apply_missing, simulate_plan
from tests.test_cases import mentions
from tests.test_score import as_prediction

ROOT = Path(__file__).parents[1]
CASES = [json.loads(p.read_text()) for p in sorted((ROOT / "data/heldout/cases").glob("*.json"))]


def test_sets_do_not_share_texts():
    old, new = {e["id"] for e, _ in examples()}, {e["id"] for e, _ in examples("data/heldout")}
    assert (len(old), len(new)) == (12, 10) and not old & new


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["case_id"])
def test_heldout_case(case):
    plan = case["plan"]
    result = simulate_plan(plan, runs=500, seed=1)
    assert 0.05 < result["deadline_probability"] < 0.99
    names = [t["name"] for t in as_prediction(plan)["tasks"]]
    assert match(plan["tasks"], names) == {i: t["id"] for i, t in enumerate(plan["tasks"])}
    for example in case["examples"]:
        text = (ROOT / "data/heldout/descriptions" / f"{example['id']}.txt").read_text()
        known = apply_missing(plan, example["missing"])
        numbers = {t[k] for t in known["tasks"] for k in ("min", "likely", "max")} - {None} | {plan["deadline_days"]}
        assert [n for n in sorted(numbers) if not mentions(text, n)] == []

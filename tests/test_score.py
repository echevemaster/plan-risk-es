import copy
import json
from pathlib import Path

import pytest

from src.score import match, score, total
from src.simulate import apply_missing

ROOT = Path(__file__).parents[1]
CASES = {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / "data/cases").glob("*.json"))}
MOVE = CASES["house-move"]["plan"]


def as_prediction(plan):
    """Write a plan the way a model would: names instead of ids."""
    names = {t["id"]: t["name"] for t in plan["tasks"]}
    tasks = [
        {"name": t["name"], "min": t["min"], "likely": t["likely"], "max": t["max"],
         "depends_on": [{"task": names[d["task"]], "type": d["type"]} for d in t["depends_on"]]}
        for t in plan["tasks"]
    ]
    return {"deadline_days": plan["deadline_days"], "tasks": tasks}


@pytest.mark.parametrize("name", CASES)
def test_perfect_prediction_scores_one(name):
    plan = CASES[name]["plan"]
    result = total([score(plan, as_prediction(plan))])
    assert {k: v for k, v in result.items() if k not in ("missing_detected", "invented")} == {
        "tasks_f1": 1, "durations": 1, "dependencies_f1": 1, "deadline": 1, "exact_plans": 1}


def test_regional_names_match():
    prediction = as_prediction(MOVE)
    prediction["tasks"][5]["name"] = "Trasteo"
    for t in prediction["tasks"]:
        for d in t["depends_on"]:
            d["task"] = d["task"].replace("Traslado", "Trasteo")
    assert total([score(MOVE, prediction)])["exact_plans"] == 1


def test_lost_task_wrong_duration_and_wrong_link():
    prediction = as_prediction(MOVE)
    prediction["tasks"][4]["max"] = 99
    prediction["tasks"][6]["depends_on"] = []
    del prediction["tasks"][1]
    result = total([score(MOVE, prediction)])
    assert result["tasks_f1"] == pytest.approx(12 / 13)  # 6 found, 7 expected
    assert result["durations"] == pytest.approx(5 / 7)
    # 7 links expected. Lost: packing->move, move->handover. The prediction still names packing.
    assert result["dependencies_f1"] == pytest.approx(2 * 5 / (7 + 6))
    assert result["exact_plans"] == 0


def test_invented_duration_is_counted():
    missing = apply_missing(MOVE, ["internet.duration"])
    honest = total([score(missing, as_prediction(missing))])
    assert (honest["missing_detected"], honest["invented"]) == (1, 0)
    lying = total([score(missing, as_prediction(MOVE))])
    assert (lying["missing_detected"], lying["invented"]) == (0, 1)


def test_link_type_matters():
    plan = CASES["software-release"]["plan"]
    prediction = as_prediction(plan)
    next(t for t in prediction["tasks"] if t["name"] == "Manual de uso")["depends_on"][0]["type"] = "FS"
    assert total([score(plan, prediction)])["dependencies_f1"] < 1


def test_unusable_answer_scores_zero():
    result = total([score(MOVE, None)])
    assert result["tasks_f1"] == result["durations"] == result["dependencies_f1"] == result["deadline"] == 0


def test_repeated_tasks_are_penalised():
    prediction = as_prediction(MOVE)
    prediction["tasks"].append(copy.deepcopy(prediction["tasks"][0]))
    assert total([score(MOVE, prediction)])["tasks_f1"] == pytest.approx(14 / 15)


def test_redundant_link_is_not_an_error():
    prediction = as_prediction(MOVE)
    prediction["tasks"][6]["depends_on"].append({"task": "Embalaje de las cosas", "type": "FS"})
    assert total([score(MOVE, prediction)])["exact_plans"] == 1


def test_rescore_uses_saved_predictions():
    from src.evaluate import rescore

    saved = {"model": "x", "total": {}, "rows": [{"id": "house-move-chat", "score": {}, "prediction": as_prediction(MOVE)}]}
    assert rescore(saved)["total"]["exact_plans"] == 1


@pytest.mark.parametrize("case,name,task", [
    ("restaurant-opening-mx", "UsoSuelo", "land_use"),
    ("restaurant-opening-mx", "ProteccionCivil", "civil_protection"),
    ("restaurant-opening-mx", "licencia_de_funcionamiento", "licence"),
    ("restaurant-opening-mx", "Aviso de COFEPRIS", "health_notice"),
])
def test_writing_style_of_names_does_not_matter(case, name, task):
    from src.score import match

    assert match(CASES[case]["plan"]["tasks"], [name]) == {0: task}


def test_moving_day_and_hiring_the_van_are_different():
    from src.score import match

    pairs = match(MOVE["tasks"], ["Conseguir flete", "Día del flete"])
    assert pairs == {0: "movers", 1: "move"}


@pytest.mark.parametrize("case, names, expected", [
    ("house-move", ["Empaque", "Conseguir flete", "Flete"], ["packing", "movers", "move"]),
    ("house-move", ["Flete"], ["movers"]),
    ("house-move", ["Apartar al fletero"], ["movers"]),
    ("house-move", ["Conseguir flete", "Día del flete"], ["movers", "move"]),
    ("software-release", ["Reqs", "Design"], ["requirements", "design"]),
    ("restaurant-opening-mx", ["Visto PC"], ["civil_protection"]),
    ("cafe-opening-ar", ["Papelerío"], ["registration"]),
])
def test_names_seen_in_real_answers_match(case, names, expected):
    pairs = match(CASES[case]["plan"]["tasks"], names)
    assert [pairs.get(j) for j in range(len(names))] == expected

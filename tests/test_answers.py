import json

from src.answers import parse

A = {"name": "Pintar", "min": 1, "likely": 2, "max": 3, "depends_on": []}
B = {"name": "Mudanza", "min": 1, "likely": 1, "max": 2, "depends_on": [{"task": "Pintar", "type": "FS"}]}
PLAN = {"deadline_days": 9, "tasks": [A, B, A]}


def test_a_correct_answer_is_read_as_it_is():
    assert parse(json.dumps(PLAN)) == PLAN
    assert parse("Plan:\n" + json.dumps(PLAN) + "\nListo") == PLAN


def test_a_plan_closed_too_early_keeps_all_its_tasks():
    a, b = json.dumps(A), json.dumps(B)
    assert parse(f'{{"deadline_days": 9, "tasks": [{a}, {b}]}}, {a}]}}') == PLAN
    assert parse(f'{{"deadline_days": 9, "tasks": [{a}]}}, {b}]}}, {a}]}}') == PLAN


def test_other_broken_answers_are_not_guessed():
    whole = json.dumps(PLAN)
    assert parse(whole[:-20]) is None
    assert parse("no hay plan") is None
    assert parse('{"tasks": []}') is None
    assert parse('{"deadline_days": 9, "tasks": [{"name": "Pintar"}]}') is None

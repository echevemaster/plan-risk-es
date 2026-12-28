import pytest

from src.assistant import clean, new_state, said_numbers, step
from src.simulate import simulate_plan


def task(name, low=None, likely=None, high=None, after=()):
    return {"name": name, "min": low, "likely": likely, "max": high,
            "depends_on": [{"task": a, "type": "FS"} for a in after]}


def answers(*plans):
    """A fake model that returns these plans, one per message."""
    queue = list(plans)
    return lambda transcript: queue.pop(0)


def suggest(transcript):
    return ["Inventario", "Compra", "Instalación"]


def test_said_numbers_reads_digits_words_weeks_and_months():
    assert said_numbers("3 días, cinco a lo sumo") >= {3, 5}
    assert 10 in said_numbers("dos semanas") and 5 in said_numbers("una semana")
    assert 126 in said_numbers("en 6 meses")
    assert said_numbers("no sé cuánto tarda") == set()
    assert {10, 15} <= said_numbers("de 2 a 3 semanas")


def test_invented_durations_are_removed():
    plan, _ = clean({"deadline_days": 30, "tasks": [task("Pintar", 2, 3, 6), task("Mudar", 1, 1, 2)]}, "pintar 3 días, de 2 a 6, y mudarme")
    assert plan["deadline_days"] is None
    assert [plan["tasks"][0][k] for k in ("min", "likely", "max")] == [2, 3, 6]
    assert [plan["tasks"][1][k] for k in ("min", "likely", "max")] == [None, None, 2]


def test_clean_fixes_order_relations_names_and_cycles():
    raw = {"deadline_days": None, "tasks": [
        task("Pintar", 6, 3, 2, ["Mudar"]), task("Mudar", 1, 1, 1, ["pintar", "Nada", "Mudar"]), task("pintar", 9, 9, 9)]}
    raw["tasks"][0]["depends_on"][0]["type"] = "SS"
    plan, _ = clean(raw, "pintar 6 3 2, antes mudar 1 9")
    assert [t["name"] for t in plan["tasks"]] == ["Pintar", "Mudar"]
    assert [plan["tasks"][0][k] for k in ("min", "likely", "max")] == [2, 3, 6]
    links = [(t["id"], d["task"], d["type"]) for t in plan["tasks"] for d in t["depends_on"]]
    assert len(links) == 1 and links[0][2] == "FS"


def test_only_a_range_uses_the_midpoint_and_says_so():
    plan, notes = clean({"deadline_days": None, "tasks": [task("Pintar", 4, 6, 8)]}, "pintar entre 4 y 8 días")
    assert plan["tasks"][0]["likely"] == 6
    assert any("Pintar" in n for n in notes)


def test_vague_request_gets_suggested_tasks_and_no_plan():
    state, reply = step(new_state(), "Hasme un cronograma en 6 meses", answers({"deadline_days": 126, "tasks": []}), suggest)
    assert "Inventario" in reply and "?" in reply
    assert state["result"] is None


def test_full_conversation_asks_then_simulates():
    names = ["Pintar", "Mudar"]
    empty = {"deadline_days": None, "tasks": [task(n) for n in names]}
    timed = {"deadline_days": None, "tasks": [task("Pintar", 2, 3, 6), task("Mudar", 1, 1, 2)]}
    linked = {"deadline_days": None, "tasks": [task("Pintar", 2, 3, 6), task("Mudar", 1, 1, 2, ["Pintar"])]}
    model = answers(empty, timed, linked, {**linked, "deadline_days": 6})
    state, reply = step(new_state(), "pintar y mudarme", model, suggest)
    assert "Pintar" in reply and "Mudar" in reply and "días hábiles" in reply
    state, reply = step(state, "pintar 3, de 2 a 6. mudar 1, máximo 2", model, suggest)
    assert "orden" in reply or "antes" in reply
    state, reply = step(state, "primero pintar", model, suggest)
    assert "plazo" in reply.lower()
    state, reply = step(state, "6 días", model, suggest)
    assert state["result"]["planned_days"] == 4
    assert "%" in reply and "Pintar" in reply


def test_unknown_duration_is_never_filled_in():
    plan = {"deadline_days": None, "tasks": [task("Pintar", 2, 3, 6), task("Permiso", 5, 10, 20, ["Pintar"])]}
    model = answers(plan, plan, plan)
    state, reply = step(new_state(), "pintar 3 días, de 2 a 6, y después el permiso", model, suggest)
    for _ in range(2):
        assert "Permiso" in reply and "Pintar" not in reply
        assert state["result"] is None
        state, reply = step(state, "no sé", model, suggest)


def test_ranges_and_deadline_are_asked_once_and_can_be_skipped():
    plan = {"deadline_days": None, "tasks": [task("A", 3, 3, 3), task("B", 4, 4, 4, ["A"])]}
    model = answers(plan, plan, plan)
    state, reply = step(new_state(), "A 3 días, B 4 después de A", model, suggest)
    assert "mínimo" in reply
    state, reply = step(state, "no sé", model, suggest)
    assert "plazo" in reply.lower()
    state, reply = step(state, "no hay", model, suggest)
    assert state["result"]["planned_days"] == 7 and state["result"]["deadline_probability"] is None


def test_unreadable_model_answer_asks_to_repeat():
    state, reply = step(new_state(), "hola", lambda t: None, suggest)
    assert "?" in reply and state["result"] is None


def test_simulation_without_deadline():
    plan = {"deadline_days": None, "tasks": [{"id": "a", "name": "A", "min": 1, "likely": 2, "max": 3, "depends_on": []}]}
    assert simulate_plan(plan, runs=100, seed=1)["deadline_probability"] is None


def test_tasks_nobody_mentioned_are_removed():
    raw = {"deadline_days": None, "tasks": [task("Permiso", 2, 4, 9), task("Mudanza", 1, 1, 2, ["Permiso"])]}
    plan, notes = clean(raw, "después me mudo, 1 día, como mucho 2")
    assert [t["name"] for t in plan["tasks"]] == ["Mudanza"] and plan["tasks"][0]["depends_on"] == []
    assert any("Permiso" in n for n in notes)


def recorder(seen, plan):
    return lambda text: seen.append(text) or plan


def test_model_never_reads_the_questions_or_rejected_ideas():
    seen, plan = [], {"deadline_days": None, "tasks": []}
    state, _ = step(new_state(), "cambiar computadoras", recorder(seen, plan), suggest)
    step(state, "comprar y enseñar", recorder(seen, plan), suggest)
    assert "Inventario" not in seen[1] and "?" not in seen[1]
    assert "cambiar computadoras" in seen[1] and "comprar y enseñar" in seen[1]


def test_accepting_the_ideas_adds_them():
    for answer in ("sí", "Dale, todas", "todas menos la compra"):
        seen, plan = [], {"deadline_days": None, "tasks": []}
        state, _ = step(new_state(), "cambiar computadoras", recorder(seen, plan), suggest)
        step(state, answer, recorder(seen, plan), suggest)
        assert "Inventario" in seen[1] and answer in seen[1]


def test_short_answers_keep_what_they_refer_to():
    seen, plan = [], {"deadline_days": None, "tasks": [task("Pintar", 2, 3, 6), task("Mudar", 1, 1, 2, ["Pintar"])]}
    state, reply = step(new_state(), "pintar 3, de 2 a 6, después mudar 1, máximo 2", recorder(seen, plan), suggest)
    assert "plazo" in reply.lower()
    step(state, "8 días", recorder(seen, plan), suggest)
    assert "plazo total: 8 días" in seen[1].lower()


def test_order_nobody_mentioned_is_removed():
    raw = {"deadline_days": None, "tasks": [task("Pintar", 1, 1, 1), task("Mudar", 1, 1, 1, ["Pintar"])]}
    assert clean(raw, "pintar 1 para mudar 1")[0]["tasks"][1]["depends_on"] == []
    assert clean(raw, "pintar 1, después mudar 1")[0]["tasks"][1]["depends_on"] != []


def test_a_said_likely_duration_beats_the_model_average():
    raw = {"deadline_days": None, "tasks": [task("Instalar", 4, 6, 8)]}
    plan, notes = clean(raw, "capacitar 7 días. instalar 5 días, de 4 a 8.")
    assert plan["tasks"][0]["likely"] == 5 and not notes


def test_plan_without_any_range_has_no_risk_estimate():
    plan = {"deadline_days": 9, "tasks": [{"id": "a", "name": "A", "min": 2, "likely": 2, "max": 2, "depends_on": []}]}
    result = simulate_plan(plan)
    assert result["planned_days"] == 2 and result["p80_days"] is None and result["deadline_probability"] is None


def test_deadline_is_read_by_code_and_does_not_become_a_duration():
    raw = {"deadline_days": 40, "tasks": [task("Capacitar gente", 1, 2, 3), task("Comprar", 5, 10, 20)]}
    said = "Hazme un cronograma en 2 meses\n\ncapacitar a la gente y comprar. comprar 2 semanas, mínimo 1 semana, máximo 4 semanas"
    plan, _ = clean(raw, said)
    assert plan["deadline_days"] == 42
    assert plan["tasks"][0]["likely"] is None and plan["tasks"][1]["likely"] == 10
    assert clean(raw, said + "\n\nPlazo total: 30")[0]["deadline_days"] == 30


def test_time_of_one_task_is_not_the_deadline():
    plan, _ = clean({"deadline_days": 3, "tasks": [task("Pintar", 3, 3, 3)]}, "pintar lo hago en 3 días")
    assert plan["deadline_days"] is None and plan["tasks"][0]["likely"] == 3


def test_one_duration_with_only_a_maximum_is_not_averaged():
    plan, notes = clean({"deadline_days": None, "tasks": [task("Mudanza", 1, None, 2)]}, "la mudanza 1 día, como mucho 2")
    assert plan["tasks"][0]["likely"] == 1 and not notes


def test_single_task_reply_says_what_was_understood():
    _, reply = step(new_state(), "pintar 3 días", answers({"deadline_days": None, "tasks": [task("Pintar", 3, 3, 3)]}), suggest)
    assert "Pintar" in reply and "Inventario" in reply


def test_a_shortened_task_name_keeps_its_durations():
    raw = {"deadline_days": None, "tasks": [task("Comprar equipos", 5, 10, 20), task("Instalar equipos", 4, 6, 8)]}
    said = "comprar los equipos e instalar los equipos\n\ncomprar 2 semanas, mínimo una semana y máximo 4 semanas. instalar 5 días, de 4 a 8"
    tasks = clean(raw, said)[0]["tasks"]
    assert [[t[k] for k in ("min", "likely", "max")] for t in tasks] == [[5, 10, 20], [4, 5, 8]]


def test_said_duration_the_model_missed_is_recovered():
    plan, _ = clean({"deadline_days": None, "tasks": [task("Mudanza", None, None, 2)]}, "la mudanza 1 día, como mucho 2")
    assert [plan["tasks"][0][k] for k in ("min", "likely", "max")] == [None, 1, 2]


def test_words_that_only_start_alike_are_not_the_same():
    plan, _ = clean({"deadline_days": 40, "tasks": [task("Comprar equipos")]}, "cambiar las computadoras en 2 meses\n\ncomprar los equipos")
    assert plan["deadline_days"] == 42
